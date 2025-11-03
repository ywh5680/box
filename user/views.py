from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from .models import User
import json


def index(request):
    """首页"""
    if 'user_id' in request.session:
        try:
            user = User.objects.get(id=request.session['user_id'], is_active=True)
            return render(request, 'index.html', {'user': user})
        except User.DoesNotExist:
            del request.session['user_id']
            return redirect('login')
    return redirect('login')


@require_http_methods(["GET", "POST"])
def register(request):
    """注册"""
    if request.method == 'GET':
        return render(request, 'register.html')
    
    try:
        data = json.loads(request.body)
        username = data.get('username', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '').strip()
        confirm_password = data.get('confirm_password', '').strip()
        # 验证数据
        if not all([username, email, password, confirm_password]):
            return JsonResponse({'success': False, 'message': '所有字段都是必填的'})
        
        if len(username) < 3:
            return JsonResponse({'success': False, 'message': '用户名至少需要3个字符'})
        
        if len(password) < 6:
            return JsonResponse({'success': False, 'message': '密码至少需要6个字符'})
        
        if password != confirm_password:
            return JsonResponse({'success': False, 'message': '两次密码输入不一致'})
        
        # 检查用户名是否已存在
        if User.objects.filter(username=username).exists():
            return JsonResponse({'success': False, 'message': '用户名已存在'})
        
        # 检查邮箱是否已存在
        if User.objects.filter(email=email).exists():
            return JsonResponse({'success': False, 'message': '邮箱已被注册'})
        
        # 创建用户
        user = User.objects.create(
            username=username,
            email=email,
            password=User.hash_password(password)
        )
        
        # 自动登录
        request.session['user_id'] = user.id
        
        return JsonResponse({'success': True, 'message': '注册成功'})
    
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'message': '无效的数据格式'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'注册失败: {str(e)}'})


@require_http_methods(["GET", "POST"])
def login(request):
    """登录"""
    if request.method == 'GET':
        return render(request, 'login.html')
    
    try:
        data = json.loads(request.body)
        username = data.get('username', '').strip()
        password = data.get('password', '').strip()
        
        # 验证数据
        if not all([username, password]):
            return JsonResponse({'success': False, 'message': '用户名和密码都是必填的'})
        
        # 查找用户
        try:
            user = User.objects.get(username=username, is_active=True)
        except User.DoesNotExist:
            return JsonResponse({'success': False, 'message': '用户名或密码错误'})
        
        # 验证密码
        if not user.check_password(password):
            return JsonResponse({'success': False, 'message': '用户名或密码错误'})
        
        # 更新最后登录时间
        user.last_login = timezone.now()
        user.save()
        
        # 设置会话
        request.session['user_id'] = user.id
        
        return JsonResponse({'success': True, 'message': '登录成功'})
    
    except json.JSONDecodeError:
        return JsonResponse({'success': False, 'message': '无效的数据格式'})
    except Exception as e:
        return JsonResponse({'success': False, 'message': f'登录失败: {str(e)}'})


def logout(request):
    """登出"""
    if 'user_id' in request.session:
        del request.session['user_id']
    return redirect('login')
