from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, permission_required
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache


def _redirect_for_user(user):
    group_destinations = (
        ('Administrador', 'admin_dashboard'),
        ('Vendedor', 'vendedor_dashboard'),
        ('Cliente', 'cliente_dashboard'),
    )
    for group_name, url_name in group_destinations:
        if user.groups.filter(name=group_name).exists():
            return redirect(url_name)
    return redirect('inicio')


def autenticacion(request):
    if request.user.is_authenticated:
        return _redirect_for_user(request.user)

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return _redirect_for_user(user)

        return render(
            request,
            'autenticacion.html',
            {
                'username': username,
                'error': 'Credenciales inválidas. Por favor, intente de nuevo.',
            },
        )

    return render(request, 'autenticacion.html')


@never_cache
@login_required
def inicio(request):
    user = request.user
    return render(
        request,
        'inicio.html',
        {
            'user_has_perm': user.has_perm('eventos.ver_evento'),
            'user_has_perms': user.has_perms(
                ['eventos.add_evento', 'eventos.change_evento']
            ),
            'user_has_module_perms': user.has_module_perms('eventos'),
            'user_groups': user.groups.all(),
            'user_permissions': user.user_permissions.all(),
        },
    )


@never_cache
@login_required
def admin_dashboard(request):
    return render(request, 'dashboard_grupo.html', {'grupo': 'Administrador'})


@never_cache
@login_required
def vendedor_dashboard(request):
    return render(request, 'dashboard_grupo.html', {'grupo': 'Vendedor'})


@never_cache
@login_required
def cliente_dashboard(request):
    return render(request, 'dashboard_grupo.html', {'grupo': 'Cliente'})


@never_cache
@permission_required('app_usuarios.view_usuario')
def solo_con_permiso_de_ver_usuarios(request):
    return HttpResponse('Tienes permiso para ver usuarios.')


def cerrar_sesion(request):
    logout(request)
    return redirect('autenticacion')
