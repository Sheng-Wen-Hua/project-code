from rest_framework import permissions, status
from rest_framework.views import APIView
from rest_framework.response import Response
from django.core.paginator import Paginator, EmptyPage
from django.utils import timezone
from .serializers import ClubSerializer, ClubMemberSerializer
from utils.permissions import IsPresident, IsStudent, IsAdmin

from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from utils.response import success, error
from django.db import transaction
from .models import Club, ClubMember, ClubApplication
from users.models import User
from activities.models import Activity, Enroll, CheckIn, ActivityResult

class ClubListCreateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        queryset = Club.objects.filter(status=1).order_by('-created_at')
        search = request.query_params.get('search')
        if search:
            queryset = queryset.filter(club_name__icontains=search)
        type_filter = request.query_params.get('type')
        if type_filter:
            queryset = queryset.filter(type=type_filter)
        page_num = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 6)
        paginator = Paginator(queryset, page_size)
        try:
            page = paginator.page(page_num)
        except (EmptyPage, TypeError):
            return Response({'code': 400, 'message': '页码无效'}, status=400)
        serializer = ClubSerializer(page, many=True)
        return Response({
            'code': 200,
            'data': {
                'total': paginator.count,
                'page': page.number,
                'page_size': int(page_size),
                'results': serializer.data
            }
        })

    def post(self, request):
        if request.user.role != 1:
            return Response({'code': 403, 'message': '仅社长可以创建社团'}, status=403)
        serializer = ClubSerializer(data=request.data)
        if serializer.is_valid():
            club = serializer.save(president=request.user, status=1)
            ClubMember.objects.create(user=request.user, club=club, role=2, status=1)
            return Response({'code': 200, 'message': '社团创建成功', 'data': ClubSerializer(club).data}, status=201)
        return Response({'code': 400, 'message': '参数错误', 'data': serializer.errors}, status=400)

class ClubDetailView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get_object(self, club_id):
        try: return Club.objects.get(pk=club_id)
        except Club.DoesNotExist: return None

    def get(self, request, club_id):
        club = self.get_object(club_id)
        if not club: return Response({'code': 404, 'message': '社团不存在'}, status=404)
        return Response({'code': 200, 'data': ClubSerializer(club).data})

    def put(self, request, club_id):
        club = self.get_object(club_id)
        if not club or club.president != request.user:
            return Response({'code': 403, 'message': '无权限'}, status=403)
        serializer = ClubSerializer(club, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({'code': 200, 'message': '修改成功'})
        return Response({'code': 400, 'message': '参数错误'}, status=400)

    def delete(self, request, club_id):
        club = self.get_object(club_id)
        if not club or club.president != request.user:
            return Response({'code': 403, 'message': '无权限'}, status=403)
        club.status = 2
        club.save()
        return Response({'code': 200, 'message': '社团已解散'})

class JoinClubView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, club_id):
        user = request.user
        # 管理员不能申请
        if user.role == 2:
            return Response({'code': 403, 'message': '管理员不能申请加入社团'}, status=403)
        # 社长不能申请自己管理的社团
        if user.role == 1:
            try:
                own_club = Club.objects.get(president=user, club_id=club_id)
                return Response({'code': 400, 'message': '不能申请加入自己管理的社团'}, status=400)
            except Club.DoesNotExist:
                pass

        try:
            club = Club.objects.get(pk=club_id, status=1)
        except Club.DoesNotExist:
            return Response({'code': 404, 'message': '社团不存在'}, status=404)

        existing = ClubMember.objects.filter(user=user, club=club).first()

        if existing:
            if existing.status == 1:
                return Response({'code': 400, 'message': '你已经是该社团成员'}, status=400)
            elif existing.status == 0:
                # 已有待审核申请，更新申请时间
                existing.apply_time = timezone.now()
                existing.save()
                return Response({'code': 200, 'message': '申请已重新提交，请等待审核'}, status=200)
            else:
                # 已拒绝或已退出，重新申请，重置状态和申请时间
                existing.status = 0
                existing.apply_time = timezone.now()
                existing.join_time = None
                existing.leave_time = None
                existing.save()
                return Response({'code': 200, 'message': '申请已重新提交，请等待审核'}, status=200)

        # 新申请
        ClubMember.objects.create(
            user=user,
            club=club,
            role=0,
            status=0,
            apply_time=timezone.now(),
            join_time=None
        )
        return Response({'code': 200, 'message': '申请已提交'}, status=200)

class LeaveClubView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    def post(self, request, club_id):
        member = ClubMember.objects.filter(user=request.user, club_id=club_id, status=1).first()
        if not member: return Response({'code': 404, 'message': '你不在该社团中'}, status=404)
        if member.role == 2: return Response({'code': 400, 'message': '社长不能退出，只能解散社团'}, status=400)
        member.status = -1
        member.leave_time = timezone.now()
        member.save()
        return Response({'code': 200, 'message': '已退出社团'})

class RemoveMemberView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsPresident]
    def post(self, request, club_id, user_id):
        try:
            club = Club.objects.get(pk=club_id, president=request.user)
        except Club.DoesNotExist:
            return Response({'code': 403, 'message': '无权限'}, status=403)
        member = ClubMember.objects.filter(user_id=user_id, club=club, status=1).first()
        if not member:
            return Response({'code': 404, 'message': '用户不在社团中'}, status=404)
        if member.role == 2:
            return Response({'code': 400, 'message': '不能移除社长'}, status=400)
        member.status = -1          # 改为 -1 表示已移除/已退出
        member.leave_time = timezone.now()
        member.save()
        return Response({'code': 200, 'message': '已移除'})

# 返回已加入社团
class MyClubsView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user
        joined_ids = ClubMember.objects.filter(user=user, status=1).values_list('club_id', flat=True)
        clubs = Club.objects.filter(club_id__in=joined_ids, status=1).order_by('-created_at')
         # 获取用户所有正式成员记录（status=1）
        member_records = ClubMember.objects.filter(user=user, status=1).select_related('club')
        club_ids = [m.club_id for m in member_records]
        
        page_num = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 10)
        paginator = Paginator(clubs, page_size)
        try:
            page = paginator.page(page_num)
        except EmptyPage:
            page = paginator.page(paginator.num_pages)
        
        serializer = ClubSerializer(page, many=True)
        return Response({
            'code': 200,
            'data': {
                'results': serializer.data,
                'total': paginator.count,
                'page': page.number,
                'page_size': int(page_size)
            }
        })

# 我的申请接口
class MyApplicationsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        # 只获取待审核的申请（status=0），并按申请时间倒序
        apps = ClubMember.objects.filter(user=user, status=0).select_related('club').order_by('-apply_time')
        
        # 分页处理（如果不需要分页可以省略，但建议保留）
        page_num = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 10)
        paginator = Paginator(apps, page_size)
        try:
            page = paginator.page(page_num)
        except EmptyPage:
            page = paginator.page(paginator.num_pages)
        
        data = []
        for a in page:
            data.append({
                'member_id': a.member_id,
                'club_id': a.club.club_id,
                'club_name': a.club.club_name,
                'status': a.status,
                'apply_time': a.apply_time.strftime('%Y-%m-%d %H:%M') if a.apply_time else ''
            })
        return Response({
            'code': 200,
            'data': {
                'results': data,
                'total': paginator.count,
                'page': page.number,
                'page_size': int(page_size)
            }
        })

class PresidentDashboardView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsPresident]
    def get(self, request, club_id):
        try: club = Club.objects.get(pk=club_id, president=request.user)
        except Club.DoesNotExist: return Response({'code': 403, 'message': '您不是该社团社长'}, status=403)
        pending = ClubMember.objects.filter(club=club, status=0).select_related('user')
        members = ClubMember.objects.filter(club=club, status=1).select_related('user')
        return Response({'code': 200, 'data': {
            'club': ClubSerializer(club).data,
            'pending': [{'user_id': m.user.user_id, 'real_name': m.user.real_name, 'apply_time': m.join_time.strftime('%Y-%m-%d %H:%M')} for m in pending],
            'members': [{'user_id': m.user.user_id, 'real_name': m.user.real_name, 'role': m.role, 'join_time': m.join_time.strftime('%Y-%m-%d %H:%M')} for m in members]
        }})

class AdminClubsView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsAdmin]
    def get(self, request):
        clubs = Club.objects.all().order_by('-created_at')
        return Response({'code': 200, 'data': ClubSerializer(clubs, many=True).data})
    def put(self, request, club_id):
        try: club = Club.objects.get(pk=club_id)
        except Club.DoesNotExist: return Response({'code': 404}, status=404)
        serializer = ClubSerializer(club, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({'code': 200, 'message': '修改成功'})
        return Response({'code': 400}, status=400)
    def delete(self, request, club_id):
        try: club = Club.objects.get(pk=club_id)
        except Club.DoesNotExist: return Response({'code': 404}, status=404)
        club.delete()  # 硬删除，或 club.status=2软删除
        return Response({'code': 200, 'message': '已删除'})
    
# 获取当前社长管理的社团信息
class MyManagedClubView(APIView):
    permission_classes = [IsAuthenticated, IsPresident]

    def get(self, request):
        club = Club.objects.filter(president=request.user).first()
        if not club:
            return error(message="您还没有创建或管理任何社团", code=404)
        serializer = ClubSerializer(club)
        return success(data=serializer.data)


# 社团成员列表
class ClubMembersView(APIView):
    permission_classes = [IsAuthenticated, IsPresident]

    def get(self, request):
        club = Club.objects.filter(president=request.user).first()
        if not club:
            return error(message="未找到您管理的社团", code=404)
        
        # 查询正式成员（status=1）
        members = ClubMember.objects.filter(club=club, status=1).select_related('user')
        
        # 搜索过滤
        search = request.query_params.get('search')
        if search:
            members = members.filter(
                Q(user__real_name__icontains=search) | Q(user__student_id__icontains=search)
            )
        
        # 分页
        page_num = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 10)
        paginator = Paginator(members, page_size)
        try:
            page = paginator.page(page_num)
        except EmptyPage:
            page = paginator.page(paginator.num_pages)
        
        # 构建返回数据
        data = []
        for m in page:
            data.append({
                'member_id': m.member_id,
                'user_id': m.user.user_id,
                'real_name': m.user.real_name,
                'student_id': m.user.student_id,
                'role': m.role,
                'join_time': m.join_time.strftime('%Y-%m-%d %H:%M:%S') if m.join_time else ''
            })
        
        return success(data={
            'results': data,
            'total': paginator.count,
            'page': page.number,
            'page_size': int(page_size)
        })

    def delete(self, request, member_id):
        # 移除成员（软删除，设置 status=0 或 -1）
        try:
            member = ClubMember.objects.get(pk=member_id, club__president=request.user)
        except ClubMember.DoesNotExist:
            return error(message="成员不存在或无权操作", code=404)
        member.status = -1
        member.leave_time = timezone.now()
        member.save()
        return success(message="已移除成员")
    
class ReviewApplicationView(APIView):
    """社长审核入社申请"""
    permission_classes = [permissions.IsAuthenticated, IsPresident]
    
    def post(self, request, club_id, user_id, action):
        try:
            club = Club.objects.get(pk=club_id, president=request.user)
        except Club.DoesNotExist:
            return Response({'code': 403, 'message': '无权限'}, status=403)
        
        member = ClubMember.objects.filter(user_id=user_id, club=club, status=0).first()
        if not member:
            return Response({'code': 404, 'message': '未找到待审核申请'}, status=404)
        
        if action == 'approve':
            member.status = 1
            member.join_time = timezone.now()
            member.save()
            return Response({'code': 200, 'message': '已同意'})
        elif action == 'reject':
            member.status = -1
            member.save()
            return Response({'code': 200, 'message': '已拒绝'})
        return Response({'code': 400, 'message': '操作无效'}, status=400)

# 入社申请管理（待审核、已通过、已拒绝）
class ClubApplicationsView(APIView):
    permission_classes = [IsAuthenticated, IsPresident]

    def get(self, request):
        club = Club.objects.filter(president=request.user).first()
        if not club:
            return error(message="未找到您管理的社团", code=404)

        status_param = request.query_params.get('status', 'pending')
        if status_param == 'pending':
            members = ClubMember.objects.filter(club=club, status=0)
        elif status_param == 'approved':
            members = ClubMember.objects.filter(club=club, status=1)
        elif status_param == 'rejected':
            members = ClubMember.objects.filter(club=club, status=-1)
        else:
            members = ClubMember.objects.filter(club=club, status=0)

        # 按申请时间倒序排列（最新申请在前）
        members = members.select_related('user').order_by('-apply_time')
         # 分页参数
        page_num = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 10)
        paginator = Paginator(members, page_size)
        try:
            page = paginator.page(page_num)
        except EmptyPage:
            page = paginator.page(paginator.num_pages)

        data = []
        for m in page:
            data.append({
                'member_id': m.member_id,
                'user_id': m.user.user_id,
                'real_name': m.user.real_name,
                'student_id': m.user.student_id,
                'apply_time': m.apply_time.strftime('%Y-%m-%d %H:%M:%S') if m.apply_time else '',
                'status': m.status,
            })
        return success(data={
            'results': data,
            'total': paginator.count,
            'page': page.number,
            'page_size': int(page_size)
        })

    def patch(self, request, app_id):
        # 审核申请
        try:
            member = ClubMember.objects.get(pk=app_id, club__president=request.user)
        except ClubMember.DoesNotExist:
            return error(message="申请记录不存在或无权操作", code=404)

        action = request.data.get('action')
        if action == 'approve':
            member.status = 1
            member.join_time = timezone.now()   # 添加这一行
            message = "已通过"
        elif action == 'reject':
            member.status = -1
            message = "已拒绝"
        else:
            return error(message="无效操作", code=400)
        member.save()
        return success(message=message)
    
class ClubPublicMembersView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, club_id):
        try:
            club = Club.objects.get(pk=club_id)
        except Club.DoesNotExist:
            return error(message="社团不存在", code=404)
        # 检查当前用户是否是该社团成员（status=1）或者是管理员
        is_member = ClubMember.objects.filter(user=request.user, club=club, status=1).exists()
        if not is_member and request.user.role != 2:
            return error(message="您不是该社团成员，无权查看成员列表", code=403)
        members = ClubMember.objects.filter(club=club, status=1).select_related('user')
        data = [{
            'member_id': m.member_id,
            'user_id': m.user.user_id,
            'real_name': m.user.real_name,
            'student_id': m.user.student_id,
            'role': m.role,
            'join_time': m.join_time.strftime('%Y-%m-%d %H:%M:%S') if m.join_time else ''
        } for m in members]
        return success(data=data)
    
class CreateClubApplicationView(APIView):
    """学生申请创建社团"""
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        user = request.user
        # 检查用户是否已经是社长
        if Club.objects.filter(president=user).exists():
            return error(message="您已经是一个社团的社长，不能再申请创建新社团", code=400)
        # 检查是否有待审核的申请
        if ClubApplication.objects.filter(applicant=user, status=0).exists():
            return error(message="您已有待审核的社团申请，请耐心等待", code=400)
        
        data = request.data
        app = ClubApplication.objects.create(
            applicant=user,
            club_name=data.get('club_name'),
            type=data.get('type', ''),
            introduction=data.get('introduction', ''),
            status=0
        )
        return success(data={'app_id': app.app_id}, message="申请已提交，等待管理员审核")

class AdminReviewClubApplicationView(APIView):
    """管理员审核社团申请"""
    permission_classes = [IsAuthenticated, IsAdmin]
    
    def post(self, request, app_id):
        try:
            app = ClubApplication.objects.get(pk=app_id)
        except ClubApplication.DoesNotExist:
            return error(message="申请不存在", code=404)
        
        action = request.data.get('action')  # 'approve' or 'reject'
        if action == 'approve':
            # 再次检查用户是否已经是社长
            if Club.objects.filter(president=app.applicant).exists():
                return error(message="该用户已经是一个社团的社长", code=400)
            # 创建社团
            club = Club.objects.create(
                club_name=app.club_name,
                type=app.type,
                introduction=app.introduction,
                president=app.applicant,
                status=1  # 直接通过
            )
            # 添加社长到成员表
            ClubMember.objects.create(
                user=app.applicant,
                club=club,
                role=2,
                status=1
            )
            # 更新用户角色为社长
            app.applicant.role = 1
            app.applicant.save()
            app.status = 1
            app.save()
            return success(message="社团创建成功，用户已成为社长")
        elif action == 'reject':
            app.status = 2
            app.save()
            return success(message="申请已拒绝")
        return error(message="无效操作", code=400)

class AdminListClubApplicationsView(APIView):
    """管理员查看所有社团创建申请"""
    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):
        apps = ClubApplication.objects.all().order_by('-apply_time')
        data = []
        for app in apps:
            data.append({
                'app_id': app.app_id,
                'applicant_id': app.applicant.user_id,
                'applicant_name': app.applicant.username,
                'club_name': app.club_name,
                'type': app.type,
                'introduction': app.introduction,
                'status': app.status,
                'apply_time': app.apply_time.strftime('%Y-%m-%d %H:%M:%S')
            })
        return success(data=data)
    
# 管理员社团管理 - 列表（支持搜索、类型筛选、分页）
class AdminClubManageView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):
        clubs = Club.objects.all().order_by('-created_at')
        # 搜索社团名称
        search = request.query_params.get('search')
        if search:
            clubs = clubs.filter(club_name__icontains=search)
        # 类型筛选
        club_type = request.query_params.get('type')
        if club_type:
            clubs = clubs.filter(type=club_type)

        page_num = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 10)
        paginator = Paginator(clubs, page_size)
        try:
            page = paginator.page(page_num)
        except EmptyPage:
            return error(message="页码无效", code=400)

        serializer = ClubSerializer(page, many=True)
        return success(data={
            'total': paginator.count,
            'page': page.number,
            'page_size': int(page_size),
            'results': serializer.data
        })
    
    def post(self, request):
        data = request.data
        club_name = data.get('club_name')
        club_type = data.get('type')
        president_student_id = data.get('president_student_id')
        
        if not club_name or not club_type or not president_student_id:
            return error(message="社团名称、类型、社长学号为必填项", code=400)
        
        # 通过学号查找用户
        try:
            president = User.objects.get(student_id=president_student_id)
        except User.DoesNotExist:
            return error(message="未找到该学号对应的用户", code=404)
        
        # 检查该用户是否已经是社长
        if Club.objects.filter(president=president).exists():
            return error(message="该用户已经是一个社团的社长", code=400)
        
        # 创建社团
        club = Club.objects.create(
            club_name=club_name,
            type=club_type,
            introduction=data.get('introduction', ''),
            president=president,
            status=1
        )
        # 添加社长到成员表
        ClubMember.objects.create(
            user=president,
            club=club,
            role=2,
            status=1
        )
        # 更新用户角色为社长
        president.role = 1
        president.save()
        
        serializer = ClubSerializer(club)
        return success(data=serializer.data, message="社团创建成功")

    def delete(self, request, club_id):
        """删除社团（级联删除相关数据）"""
        try:
            club = Club.objects.get(pk=club_id)
        except Club.DoesNotExist:
            return error(message="社团不存在", code=404)

        # 获取原社长
        president = club.president

        with transaction.atomic():
            # 删除该社团下的所有活动（级联删除报名、签到、成果等）
            Activity.objects.filter(club=club).delete()
            # 删除社团成员记录
            ClubMember.objects.filter(club=club).delete()
            # 删除社团本身
            club.delete()

        # 如果原社长现在没有担任任何社团的社长，将其角色改为学生
        if not Club.objects.filter(president=president).exists():
            president.role = 0
            president.save()

        return success(message="社团已删除，相关数据已清理")
    def put(self, request, club_id):
        try:
            club = Club.objects.get(pk=club_id)
        except Club.DoesNotExist:
            return error(message="社团不存在", code=404)
        data = request.data
        if 'club_name' in data:
            club.club_name = data['club_name']
        if 'type' in data:
            club.type = data['type']
        if 'introduction' in data:
            club.introduction = data['introduction']
        club.save()
        serializer = ClubSerializer(club)
        return success(data=serializer.data, message="修改成功")

# 学生申请创建社团的待审核列表（管理员审核）
class AdminClubApplicationListView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def get(self, request):
        apps = ClubApplication.objects.filter(status=0).order_by('-apply_time')
        data = []
        for app in apps:
            data.append({
                'app_id': app.app_id,
                'applicant_id': app.applicant.user_id,
                'applicant_name': app.applicant.username,
                'club_name': app.club_name,
                'type': app.type,
                'introduction': app.introduction,
                'apply_time': app.apply_time.strftime('%Y-%m-%d %H:%M:%S')
            })
        return success(data=data)


class AdminReviewClubApplicationView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]

    def post(self, request, app_id):
        try:
            app = ClubApplication.objects.get(pk=app_id)
        except ClubApplication.DoesNotExist:
            return error(message="申请不存在", code=404)

        action = request.data.get('action')  # 'approve' or 'reject'
        with transaction.atomic():
            if action == 'approve':
                # 检查申请人是否已经是社长
                if Club.objects.filter(president=app.applicant).exists():
                    return error(message="该用户已经是一个社团的社长", code=400)
                # 创建社团
                club = Club.objects.create(
                    club_name=app.club_name,
                    type=app.type,
                    introduction=app.introduction or '',
                    president=app.applicant,
                    status=1
                )
                # 添加社长到成员表
                ClubMember.objects.create(
                    user=app.applicant,
                    club=club,
                    role=2,
                    status=1
                )
                # 更新用户角色为社长
                app.applicant.role = 1
                app.applicant.save()
                app.status = 1
                app.save()
                return success(message="社团创建成功，用户已成为社长")
            elif action == 'reject':
                app.status = 2
                app.save()
                return success(message="申请已拒绝")
        return error(message="无效操作", code=400)