from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count, Sum, Q
from django.utils import timezone
from datetime import timedelta
from users.models import User
from clubs.models import Club
from activities.models import Activity, Enroll, CheckIn, ActivityResult
from utils.response import success, error
from utils.permissions import IsAdmin, IsPresident
import openpyxl
from openpyxl.utils import get_column_letter
from django.http import HttpResponse
from django.core.paginator import Paginator, EmptyPage

from django.db.models import Count, Q
from activities.models import Enroll
from clubs.models import Club, ClubMember
from openpyxl import Workbook
from django.http import HttpResponse
from datetime import datetime

class DashboardStatsView(APIView):
    permission_classes = [IsAuthenticated, IsAdmin]
    def get(self, request):
        user_total = User.objects.filter(status=1).count()
        club_total = Club.objects.filter(status=1).count()
        activity_total = Activity.objects.filter(status__in=[1,2,3]).count()
        result_total = ActivityResult.objects.count()
        return success(data={
            'user_total': user_total,
            'club_total': club_total,
            'activity_total': activity_total,
            'result_total': result_total
        })

class ReportSummaryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        # 社长只统计自己社团，管理员统计所有社团（已结束的活动）
        if user.role == 1:
            club = Club.objects.filter(president=user).first()
            if not club:
                return error(message="未找到您管理的社团", code=404)
            activities = Activity.objects.filter(club=club, status=3).order_by('-event_time')
        else:
            # 管理员或其他角色可查看全部（可根据需要调整）
            activities = Activity.objects.filter(status=3).order_by('-event_time')

        # 日期筛选（可选）
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        if start_date and end_date:
            activities = activities.filter(event_time__range=[start_date, end_date])

        # 构建报表数据
        report_data = []
        for act in activities:
            enroll_count = Enroll.objects.filter(activity=act).count()
            checkin_count = Enroll.objects.filter(activity=act, checkin_status=1).count()
            rate = round(checkin_count / enroll_count * 100, 2) if enroll_count > 0 else 0
            report_data.append({
                'club_name': act.club.club_name,
                'activity_name': act.title,
                'event_time': act.event_time.strftime('%Y-%m-%d %H:%M'),
                'enroll_count': enroll_count,
                'checkin_count': checkin_count,
                'participation_rate': f"{rate}%"
            })

        # 导出 Excel
        export = request.query_params.get('export')
        if export:
            wb = Workbook()
            ws = wb.active
            ws.title = "活动总结报表"
            headers = ['社团名称', '活动名称', '活动时间', '报名人数', '签到人数', '参与率']
            ws.append(headers)
            for row in report_data:
                ws.append([row['club_name'], row['activity_name'], row['event_time'], row['enroll_count'], row['checkin_count'], row['participation_rate']])
            response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
            response['Content-Disposition'] = f'attachment; filename=activity_report_{datetime.now().strftime("%Y%m%d")}.xlsx'
            wb.save(response)
            return response

        return success(data=report_data)

    def post(self, request):
        # 导出Excel
        data = self.get(request).data.get('data', [])
        if not data:
            return error(message="无数据可导出", code=400)
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "活动总结报表"
        headers = ['社团名称', '活动名称', '活动时间', '报名人数', '签到人数', '参与率']
        ws.append(headers)
        for row in data:
            ws.append([row['club_name'], row['activity_name'], row['event_time'], row['enroll_count'], row['checkin_count'], row['participation_rate']])
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename=activity_report.xlsx'
        wb.save(response)
        return response

class MemberParticipationView(APIView):
    permission_classes = [IsAuthenticated, IsPresident]

    def get(self, request):
        club = Club.objects.filter(president=request.user).first()
        if not club:
            return error(message="未找到您管理的社团", code=404)
        members = ClubMember.objects.filter(club=club, status=1).exclude(role=2).select_related('user')
        
        search = request.query_params.get('search')
        if search:
            members = members.filter(user__real_name__icontains=search)
        
        # 先统计所有成员的参与次数
        stats = []
        for m in members:
            count = Enroll.objects.filter(
                user=m.user,
                activity__club=club,
                checkin_status=1
            ).count()
            stats.append({
                'user_id': m.user.user_id,
                'real_name': m.user.real_name,
                'participation_count': count
            })
        stats.sort(key=lambda x: x['participation_count'], reverse=True)
        
        # 如果请求中带了分页参数，则返回分页数据；否则返回全部数据
        page_num = request.query_params.get('page')
        if page_num is not None:
            page_size = request.query_params.get('page_size', 10)
            paginator = Paginator(stats, page_size)
            try:
                page = paginator.page(page_num)
            except EmptyPage:
                page = paginator.page(paginator.num_pages)
            return success(data={
                'results': page.object_list,
                'total': paginator.count,
                'page': page.number,
                'page_size': int(page_size)
            })
        else:
            return success(data=stats)
    
class ReportSummaryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        if user.role == 1:
            club = Club.objects.filter(president=user).first()
            if not club:
                return error(message="未找到您管理的社团", code=404)
            activities = Activity.objects.filter(club=club, status=3).order_by('-event_time')
        else:
            activities = Activity.objects.filter(status=3).order_by('-event_time')

        # 日期范围筛选
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        if start_date and end_date:
            activities = activities.filter(event_time__range=[start_date, end_date])

        # 构建报表数据（先全部计算，再分页）
        all_report_data = []
        for act in activities:
            enroll_count = Enroll.objects.filter(activity=act).count()
            checkin_count = Enroll.objects.filter(activity=act, checkin_status=1).count()
            rate = round(checkin_count / enroll_count * 100, 2) if enroll_count > 0 else 0
            all_report_data.append({
                'club_name': act.club.club_name,
                'activity_name': act.title,
                'event_time': act.event_time.strftime('%Y-%m-%d %H:%M'),
                'enroll_count': enroll_count,
                'checkin_count': checkin_count,
                'participation_rate': f"{rate}%"
            })

        # 分页参数
        page_num = request.query_params.get('page', 1)
        page_size = request.query_params.get('page_size', 10)
        paginator = Paginator(all_report_data, page_size)
        try:
            page = paginator.page(page_num)
        except EmptyPage:
            page = paginator.page(paginator.num_pages)

        # 导出时忽略分页，返回全部数据
        export = request.query_params.get('export')
        if export:
            wb = Workbook()
            ws = wb.active
            ws.title = "活动总结报表"
            headers = ['社团名称', '活动名称', '活动时间', '报名人数', '签到人数', '参与率']
            ws.append(headers)
            for row in all_report_data:
                ws.append([row['club_name'], row['activity_name'], row['event_time'], row['enroll_count'], row['checkin_count'], row['participation_rate']])
            response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
            response['Content-Disposition'] = f'attachment; filename=activity_report_{datetime.now().strftime("%Y%m%d")}.xlsx'
            wb.save(response)
            return response

        return success(data={
            'results': page.object_list,
            'total': paginator.count,
            'page': page.number,
            'page_size': int(page_size)
        })