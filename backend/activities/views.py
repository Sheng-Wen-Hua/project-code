from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework import permissions, status
from django.db import transaction
from django.utils import timezone
import random
import string
from .models import Activity, Enroll, CheckIn, ActivityResult
from .serializers import ActivitySerializer, EnrollSerializer, ActivityResultSerializer
from utils.response import success, error
from utils.permissions import IsStudent, IsPresident, IsAdmin
from clubs.models import Club

from django.core.paginator import Paginator, EmptyPage

from rest_framework.parsers import MultiPartParser, FormParser
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import os

class ActivityListCreateView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        qs = Activity.objects.filter(status=1).order_by('-event_time')
        
        # 筛选条件
        club_type = request.query_params.get('club_type')
        if club_type:
            qs = qs.filter(club__type=club_type)
        
        # 时间筛选（支持 week, month, semester）
        time_filter = request.query_params.get('time_filter')
        if time_filter == 'week':
            qs = qs.filter(event_time__gte=timezone.now() - timezone.timedelta(days=7))
        elif time_filter == 'month':
            qs = qs.filter(event_time__gte=timezone.now() - timezone.timedelta(days=30))
        elif time_filter == 'semester':
            qs = qs.filter(event_time__gte=timezone.now() - timezone.timedelta(days=180))
        
        # 日期范围筛选（前端传递 start_date, end_date）
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        if start_date and end_date:
            qs = qs.filter(event_time__range=[start_date, end_date])
        
        search = request.query_params.get('search')
        if search:
            qs = qs.filter(title__icontains=search)
        
        # 分页
        page_num = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 9)
        paginator = Paginator(qs, page_size)
        try:
            page = paginator.page(page_num)
        except EmptyPage:
            return success(data={'results': [], 'total': 0, 'page': page_num, 'page_size': page_size})
        
        serializer = ActivitySerializer(page, many=True)
        return success(data={
            'results': serializer.data,
            'total': paginator.count,
            'page': page.number,
            'page_size': int(page_size)
        })

    def post(self, request):
        # 社长发布活动，需要校验用户是该社团社长
        user = request.user
        data = request.data
        club_id = data.get('club_id')
        try:
            club = Club.objects.get(pk=club_id)
        except Club.DoesNotExist:
            return error(message="社团不存在", code=400)
        if user.role != 1 or club.president != user:
            return error(message="只有社团社长可以发布活动", code=403)
        serializer = ActivitySerializer(data=data)
        if serializer.is_valid():
            serializer.save(club=club, status=1)  # 直接可报名，跳过审核
            return success(data=serializer.data, message="活动发布成功")
        return error(message=serializer.errors, code=400)

class ActivityDetailView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request, pk):
        try:
            act = Activity.objects.get(pk=pk)
            serializer = ActivitySerializer(act)
            return success(data=serializer.data)   # success 函数已封装 {code, message, data}
        except Activity.DoesNotExist:
            return error(message="活动不存在", code=404)
        except Exception as e:
            return error(message=str(e), code=500)

    def put(self, request, pk):
        try:
            act = Activity.objects.get(pk=pk)
        except Activity.DoesNotExist:
            return error(message="活动不存在", code=404)
        user = request.user
        # 允许管理员（role=2）或社长（role=1）且是自己的社团
        if user.role != 2 and (user.role != 1 or act.club.president != user):
            return error(message="无权限修改", code=403)
        serializer = ActivitySerializer(act, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return success(message="更新成功")
        return error(message=serializer.errors, code=400)

    def delete(self, request, pk):
        try:
            act = Activity.objects.get(pk=pk)
        except Activity.DoesNotExist:
            return error(message="活动不存在", code=404)
        user = request.user
        # 允许管理员或社长（且是自己的社团）删除
        if user.role != 2 and (user.role != 1 or act.club.president != user):
            return error(message="无权限删除", code=403)
        # 硬删除（彻底删除活动及相关数据）
        act.delete()
        return success(message="活动已删除")

class EnrollActivityView(APIView):
    permission_classes = [IsAuthenticated]
    @transaction.atomic
    def post(self, request, pk):
        user = request.user
        try:
            act = Activity.objects.select_for_update().get(pk=pk)
        except Activity.DoesNotExist:
            return error(message="活动不存在", code=404)
        if act.status != 1:
            return error(message="活动当前不可报名", code=400)
        if Enroll.objects.filter(user=user, activity=act).exists():
            return error(message="你已经报名过该活动", code=400)
        if act.current_participants >= act.max_participants:
            return error(message="报名人数已满", code=400)
        Enroll.objects.create(user=user, activity=act, checkin_status=0)
        act.current_participants += 1
        act.save()
        return success(message="报名成功")

class CancelEnrollView(APIView):
    permission_classes = [IsAuthenticated]
    @transaction.atomic
    def post(self, request, pk):
        user = request.user
        try:
            act = Activity.objects.select_for_update().get(pk=pk)
        except Activity.DoesNotExist:
            return error(message="活动不存在", code=404)
        enroll = Enroll.objects.filter(user=user, activity=act).first()
        if not enroll:
            return error(message="你没有报名该活动", code=400)
        if act.status != 1:
            return error(message="活动已开始或已结束，无法取消", code=400)
        enroll.delete()
        act.current_participants -= 1
        act.save()
        return success(message="取消报名成功")

class GenerateCheckinCodeView(APIView):
    permission_classes = [IsAuthenticated, IsPresident]
    def post(self, request, pk):
        try:
            act = Activity.objects.get(pk=pk)
        except Activity.DoesNotExist:
            return error(message="活动不存在", code=404)
        if act.club.president != request.user:
            return error(message="只有社长可以生成签到码", code=403)
        if act.status != 2:  # 进行中
            return error(message="活动未开始或已结束", code=400)
        code = ''.join(random.choices(string.digits, k=6))
        act.checkin_code = code
        #有效期设置为活动结束时间（开始时间+6小时）
        from django.utils import timezone
        act.code_expiry = act.event_time + timezone.timedelta(hours=6)
        act.save()
        return success(data={"code": code}, message="签到码生成成功")

class CheckinView(APIView):
    permission_classes = [IsAuthenticated]
    def post(self, request, pk):
        user = request.user
        code = request.data.get('code')
        try:
            act = Activity.objects.get(pk=pk)
        except Activity.DoesNotExist:
            return error(message="活动不存在", code=404)
        if act.status != 2:
            return error(message="活动不在进行中", code=400)
        if act.checkin_code != code or act.code_expiry < timezone.now():
            return error(message="签到码无效或已过期", code=400)
        enroll = Enroll.objects.filter(user=user, activity=act).first()
        if not enroll:
            return error(message="你没有报名该活动", code=400)
        if enroll.checkin_status == 1:
            return error(message="你已经签到过了", code=400)
        # 记录签到
        CheckIn.objects.create(user=user, activity=act, check_code=code, status=1)
        enroll.checkin_status = 1
        enroll.checkin_time = timezone.now()
        enroll.save()
        return success(message="签到成功")

class ActivityResultView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk=None):
        if pk:
            # 详情逻辑不变
            try:
                result = ActivityResult.objects.select_related('activity__club').get(pk=pk)
                return success(data=ActivityResultSerializer(result).data)
            except ActivityResult.DoesNotExist:
                return error(message="成果不存在", code=404)
        else:
            qs = ActivityResult.objects.select_related('activity__club').order_by('-upload_time')
            # 所有人都能看到所有成果，不再根据角色过滤
            search = request.query_params.get('search')
            if search:
                qs = qs.filter(activity__title__icontains=search)
            # 分页
            page_num = request.query_params.get('page', 1)
            page_size = request.query_params.get('page_size', 10)
            paginator = Paginator(qs, page_size)
            try:
                page = paginator.page(page_num)
            except EmptyPage:
                return success(data={'results': [], 'total': 0})
            serializer = ActivityResultSerializer(page, many=True)
            return success(data={
                'results': serializer.data,
                'total': paginator.count,
                'page': page.number,
                'page_size': int(page_size)
            })

    def post(self, request):
        # 打印调试信息
        print("=== 上传请求 ===")
        print("request.FILES:", request.FILES)
        print("request.data:", request.data)

        activity_id = request.data.get('activity')
        if not activity_id:
            return error(message="缺少活动ID", code=400)
        try:
            act = Activity.objects.get(pk=activity_id)
        except Activity.DoesNotExist:
            return error(message="活动不存在", code=404)

        user = request.user
        if user.role != 1 or act.club.president != user:
            return error(message="无权限", code=403)

        if act.status != 3:
            return error(message="活动未结束，不能上传成果", code=400)

        content = request.data.get('content', '').strip()
        if not content:
            return error(message="成果内容不能为空", code=400)

        # 处理图片
        image_url = None
        image_file = request.FILES.get('image')
        if image_file:
            allowed_types = ['image/jpeg', 'image/png', 'image/gif']
            if image_file.content_type not in allowed_types:
                return error(message="只支持jpg、png、gif格式图片", code=400)
            if image_file.size > 5 * 1024 * 1024:
                return error(message="图片大小不能超过5MB", code=400)

            # 生成唯一文件名
            ext = os.path.splitext(image_file.name)[1]
            filename = f"activity_results/act_{activity_id}_{int(timezone.now().timestamp())}{ext}"
            saved_path = default_storage.save(filename, ContentFile(image_file.read()))
            print(f"文件保存路径: {saved_path}")
            # 生成完整 URL
            url = default_storage.url(saved_path)
            image_url = request.build_absolute_uri(url)
            print(f"图片 URL: {image_url}")

        # 创建记录
        result = ActivityResult.objects.create(
            activity=act,
            content=content,
            image_url=image_url
        )
        serializer = ActivityResultSerializer(result)
        return success(data=serializer.data, message="成果上传成功")

        # 创建成果记录
        result = ActivityResult.objects.create(
            activity=act,
            content=content,
            image_url=image_url
        )
        serializer = ActivityResultSerializer(result)
        return success(data=serializer.data, message="成果上传成功")

    def put(self, request, pk):
        try:
            result = ActivityResult.objects.select_related('activity__club').get(pk=pk)
        except ActivityResult.DoesNotExist:
            return error(message="成果不存在", code=404)
        user = request.user
        # 允许管理员(role=2) 或 社长(role=1)且是本人社团
        if user.role != 2 and (user.role != 1 or result.activity.club.president != user):
            return error(message="无权限修改", code=403)
        # 以下为更新逻辑（接收 content, image 等）
        content = request.data.get('content')
        if content is not None:
            result.content = content
        # 处理图片上传（如果有）
        image_file = request.FILES.get('image')
        clear_image = request.data.get('clear_image') == 'true'
        if image_file:
            # 保存新图片，删除旧图片...
            pass
        elif clear_image:
            # 删除图片...
            pass
        result.save()
        serializer = ActivityResultSerializer(result)
        return success(data=serializer.data, message="更新成功")

    def delete(self, request, pk):
        try:
            result = ActivityResult.objects.select_related('activity__club').get(pk=pk)
        except ActivityResult.DoesNotExist:
            return error(message="成果不存在", code=404)
        user = request.user
        if user.role != 2 and (user.role != 1 or result.activity.club.president != user):
            return error(message="无权限删除", code=403)
        result.delete()
        return success(message="删除成功")
    
from django.core.paginator import Paginator, EmptyPage

class MyClubActivitiesView(APIView):
    """社长查看自己社团的所有活动（支持分页）"""
    permission_classes = [IsAuthenticated, IsPresident]

    def get(self, request):
        club = Club.objects.filter(president=request.user).first()
        if not club:
            return error(message="未找到您管理的社团", code=404)
        activities = Activity.objects.filter(club=club).order_by('-event_time')

        search = request.query_params.get('search')
        if search:
            activities = activities.filter(title__icontains=search)
        club_type = request.query_params.get('club_type')
        if club_type:
            activities = activities.filter(club__type=club_type)
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        if start_date and end_date:
            activities = activities.filter(event_time__range=[start_date, end_date])
        status_filter = request.query_params.get('status')
        if status_filter:
            activities = activities.filter(status=status_filter)
        
        # 分页参数
        page_num = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 10)
        paginator = Paginator(activities, page_size)
        try:
            page = paginator.page(page_num)
        except EmptyPage:
            page = paginator.page(paginator.num_pages)
        
        serializer = ActivitySerializer(page, many=True)
        return success(data={
            'results': serializer.data,
            'total': paginator.count,
            'page': page.number,
            'page_size': int(page_size)
        })

class ActivityEnrollmentsView(APIView):
    permission_classes = [IsAuthenticated, IsPresident]

    def get(self, request, pk):
        try:
            activity = Activity.objects.get(pk=pk, club__president=request.user)
        except Activity.DoesNotExist:
            return error(message="活动不存在或无权查看", code=404)
        enrollments = Enroll.objects.filter(activity=activity).select_related('user')

        # 分页参数
        page_num = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 10)
        paginator = Paginator(enrollments, page_size)
        try:
            page = paginator.page(page_num)
        except EmptyPage:
            page = paginator.page(paginator.num_pages)

        data = []
        for e in page:
            data.append({
                'user_id': e.user.user_id,
                'real_name': e.user.real_name,
                'student_id': e.user.student_id,
                'checkin_status': e.checkin_status,
                'enroll_time': e.enroll_time.strftime('%Y-%m-%d %H:%M:%S'),
                'checkin_time': e.checkin_time.strftime('%Y-%m-%d %H:%M:%S') if e.checkin_time else None,
            })
        return success(data={
            'results': data,
            'total': paginator.count,
            'page': page.number,
            'page_size': int(page_size)
        })

class ManualCheckinView(APIView):
    """社长替学生签到"""
    permission_classes = [IsAuthenticated, IsPresident]

    def post(self, request, activity_id, user_id):
        try:
            activity = Activity.objects.get(pk=activity_id, club__president=request.user)
        except Activity.DoesNotExist:
            return error(message="活动不存在或无权操作", code=404)
        if activity.status != 2:  # 不是进行中
            return error(message="活动不是进行中，无法签到", code=400)
        try:
            enroll = Enroll.objects.get(activity=activity, user_id=user_id)
        except Enroll.DoesNotExist:
            return error(message="该学生未报名此活动", code=404)
        if enroll.checkin_status == 1:
            return error(message="该学生已签到", code=400)
        enroll.checkin_status = 1
        enroll.checkin_time = timezone.now()
        enroll.save()
        # 同时记录签到表
        CheckIn.objects.create(
            user_id=user_id,
            activity=activity,
            check_code='manual',
            status=1
        )
        return success(message="签到成功")

class MyClubActivityResultsView(APIView):
    permission_classes = [IsAuthenticated, IsPresident]

    def get(self, request):
        club = Club.objects.filter(president=request.user).first()
        if not club:
            return error(message="未找到您管理的社团", code=404)
        results = ActivityResult.objects.filter(activity__club=club).order_by('-upload_time')
        search = request.query_params.get('search')
        if search:
            results = results.filter(activity__title__icontains=search)
        # 分页
        from django.core.paginator import Paginator
        page_num = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 10)
        paginator = Paginator(results, page_size)
        page = paginator.get_page(page_num)
        serializer = ActivityResultSerializer(page, many=True)
        return success(data={
            'results': serializer.data,
            'total': paginator.count
        })

class MyActivitiesView(APIView):
    """学生查看自己已报名的活动列表"""
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        enrollments = Enroll.objects.filter(user=request.user).select_related('activity', 'activity__club').order_by('-enroll_time')
        
        page_num = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 10)
        paginator = Paginator(enrollments, page_size)
        try:
            page = paginator.page(page_num)
        except EmptyPage:
            page = paginator.page(paginator.num_pages)
        
        data = []
        for e in page:
            act = e.activity
            data.append({
                'enroll_id': e.enroll_id,
                'activity_id': act.activity_id,
                'title': act.title,
                'event_time': act.event_time,
                'location': act.location,
                'status': act.status,
                'checkin_status': e.checkin_status,
                'club_name': act.club.club_name,
            })
        return success(data={
            'results': data,
            'total': paginator.count,
            'page': page.number,
            'page_size': int(page_size)
        })
    
class MyClubFinishedActivitiesView(APIView):
    permission_classes = [IsAuthenticated, IsPresident]

    def get(self, request):
        club = Club.objects.filter(president=request.user).first()
        if not club:
            return error(message="未找到您管理的社团", code=404)
        activities = Activity.objects.filter(club=club, status=3).order_by('-event_time')

        # 分页参数
        page_num = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 10)
        paginator = Paginator(activities, page_size)
        try:
            page = paginator.page(page_num)
        except EmptyPage:
            page = paginator.page(paginator.num_pages)

        serializer = ActivitySerializer(page, many=True)
        return success(data={
            'results': serializer.data,
            'total': paginator.count,
            'page': page.number,
            'page_size': int(page_size)
        })