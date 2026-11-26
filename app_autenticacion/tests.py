from django.test import TestCase
from django.contrib.auth.models import Group, User


class AutenticacionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='ana', password='clave-segura')

    def test_pagina_principal_muestra_autenticacion(self):
        response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Iniciar sesión')

    def test_autenticacion_correcta_inicia_sesion_y_redirige_a_inicio(self):
        response = self.client.post(
            '/autenticacion/',
            {'username': 'ana', 'password': 'clave-segura'},
        )

        self.assertRedirects(response, '/inicio/')
        self.assertTrue(response.wsgi_request.user.is_authenticated)

    def test_credenciales_invalidas_muestran_mensaje(self):
        response = self.client.post(
            '/autenticacion/',
            {'username': 'ana', 'password': 'incorrecta'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Credenciales inválidas.')
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_inicio_requiere_autenticacion(self):
        response = self.client.get('/inicio/')

        self.assertRedirects(
            response,
            '/autenticacion/?next=/inicio/',
        )

    def test_inicio_muestra_propiedades_del_usuario(self):
        self.client.force_login(self.user)
        response = self.client.get('/inicio/')

        self.assertEqual(response.status_code, 200)
        self.assertIn('no-store', response['Cache-Control'])
        self.assertContains(response, "event.persisted")
        self.assertContains(response, 'is_authenticated')
        self.assertContains(response, "has_perm('eventos.ver_evento')")
        self.assertContains(response, 'groups.all()')
        self.assertContains(response, 'user_permissions.all()')

    def test_grupo_redirige_a_su_panel(self):
        grupo = Group.objects.create(name='Vendedor')
        self.user.groups.add(grupo)

        response = self.client.post(
            '/autenticacion/',
            {'username': 'ana', 'password': 'clave-segura'},
        )
        self.assertRedirects(response, '/vendedor-dashboard/')

        response = self.client.get('/admin-dashboard/')
        self.assertEqual(response.status_code, 200)

    def test_vista_requiere_permiso_de_usuarios(self):
        self.client.force_login(self.user)
        response = self.client.get('/usuarios/')
        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response['Location'],
            '/autenticacion/?next=/usuarios/',
        )

        superuser = User.objects.create_superuser(
            username='admin',
            password='clave-segura',
            email='admin@example.com',
        )
        self.client.force_login(superuser)
        response = self.client.get('/usuarios/')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Tienes permiso para ver usuarios.')

    def test_cerrar_sesion(self):
        self.client.force_login(self.user)
        response = self.client.get('/cerrar-sesion/')
        self.assertRedirects(response, '/autenticacion/')
        self.assertNotIn('_auth_user_id', self.client.session)
