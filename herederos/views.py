from rest_framework             import status
from rest_framework.views       import APIView
from rest_framework.response    import Response
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Usuario, Calzado, Categoria, Proveedor, Movimiento, TipoMovimiento
from .serializers import (
    RegistroUsuarioSerializer, UsuarioLoginSerializer,
    CalzadoSerializer, CategoriaSerializer, ProveedorSerializer, MovimientoSerializer
)
import hashlib

def get_tokens_for_user(usuario):
    refresh = RefreshToken()
    refresh['user_id'] = usuario.id_usuario
    refresh['usuario'] = usuario.usuario
    refresh['rol']     = usuario.id_rol.nombre_rol
    return {
        'refresh': str(refresh),
        'access':  str(refresh.access_token),
    }

class RegistroUsuarioView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        serializer = RegistroUsuarioSerializer(data=request.data)
        if serializer.is_valid():
            usuario = serializer.save()
            return Response({
                'mensaje': 'Usuario registrado exitosamente.',
                'usuario': UsuarioLoginSerializer(usuario).data,
                'tokens':  get_tokens_for_user(usuario),
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class LoginView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        usuario_input  = request.data.get('usuario')
        password_input = request.data.get('password')
        if not usuario_input or not password_input:
            return Response({'error': 'Usuario y contraseña son requeridos.'}, status=status.HTTP_400_BAD_REQUEST)
        password_hash = hashlib.sha256(password_input.encode()).hexdigest()
        try:
            usuario = Usuario.objects.get(usuario=usuario_input, password=password_hash)
        except Usuario.DoesNotExist:
            return Response({'error': 'Usuario o contraseña incorrectos.'}, status=status.HTTP_401_UNAUTHORIZED)
        if not usuario.activo:
            return Response({'error': 'Usuario inactivo. Contacte al administrador.'}, status=status.HTTP_403_FORBIDDEN)
        from django.utils import timezone
        usuario.ultimo_acceso = timezone.now()
        usuario.save(update_fields=['ultimo_acceso'])
        return Response({
            'mensaje': f'Bienvenido, {usuario.nombre}!',
            'usuario': UsuarioLoginSerializer(usuario).data,
            'tokens':  get_tokens_for_user(usuario),
        }, status=status.HTTP_200_OK)

class LogoutView(APIView):
    permission_classes = [AllowAny]
    def post(self, request):
        return Response({'mensaje': 'Sesión cerrada correctamente.'}, status=status.HTTP_200_OK)

class PerfilView(APIView):
    permission_classes = [AllowAny]
    def get(self, request):
        try:
            usuario = Usuario.objects.get(pk=request.user.id_usuario)
            return Response(UsuarioLoginSerializer(usuario).data)
        except Usuario.DoesNotExist:
            return Response({'error': 'Usuario no encontrado.'}, status=status.HTTP_404_NOT_FOUND)

class ListaUsuariosView(APIView):
    permission_classes = [AllowAny]
    def get(self, request):
        # ✅ Solo trae empleados activos
        usuarios = Usuario.objects.select_related('id_rol').filter(activo=True).order_by('nombre')
        serializer = UsuarioLoginSerializer(usuarios, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

class EditarUsuarioView(APIView):
    permission_classes = [AllowAny]

    def put(self, request, pk):
        try:
            usuario = Usuario.objects.get(pk=pk)
        except Usuario.DoesNotExist:
            return Response({'error': 'Usuario no encontrado.'}, status=status.HTTP_404_NOT_FOUND)

        data = request.data

        if 'nombre' in data:
            usuario.nombre = data['nombre']
        if 'apellidos' in data:
            usuario.apellidos = data['apellidos']
        if 'usuario' in data:
            if Usuario.objects.filter(usuario=data['usuario']).exclude(pk=pk).exists():
                return Response({'usuario': 'Este usuario ya existe.'}, status=status.HTTP_400_BAD_REQUEST)
            usuario.usuario = data['usuario']
        if 'mail' in data:
            if Usuario.objects.filter(mail=data['mail']).exclude(pk=pk).exists():
                return Response({'mail': 'Este correo ya está registrado.'}, status=status.HTTP_400_BAD_REQUEST)
            usuario.mail = data['mail']
        if 'fecha_ingreso' in data:
            usuario.fecha_ingreso = data['fecha_ingreso']
        if 'password' in data and data['password']:
            if data['password'] != data.get('password2', ''):
                return Response({'password': 'Las contraseñas no coinciden.'}, status=status.HTTP_400_BAD_REQUEST)
            usuario.password = hashlib.sha256(data['password'].encode()).hexdigest()

        usuario.save()
        return Response(UsuarioLoginSerializer(usuario).data, status=status.HTTP_200_OK)

    # ✅ NUEVO: soft delete
    def delete(self, request, pk):
        try:
            usuario = Usuario.objects.get(pk=pk)
        except Usuario.DoesNotExist:
            return Response({'error': 'Usuario no encontrado.'}, status=status.HTTP_404_NOT_FOUND)

        usuario.activo = False
        usuario.save(update_fields=['activo'])
        return Response({'mensaje': 'Empleado desactivado correctamente.'}, status=status.HTTP_200_OK)

# ============================================================
# CALZADO
# ============================================================
class CalzadoListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        calzados = Calzado.objects.filter(activo=True).select_related('id_categoria', 'id_proveedor')
        serializer = CalzadoSerializer(calzados, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = CalzadoSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class CalzadoDetailView(APIView):
    permission_classes = [AllowAny]

    def get_object(self, pk):
        try:
            return Calzado.objects.get(pk=pk, activo=True)
        except Calzado.DoesNotExist:
            return None

    def put(self, request, pk):
        calzado = self.get_object(pk)
        if not calzado:
            return Response({'error': 'Calzado no encontrado.'}, status=status.HTTP_404_NOT_FOUND)
        serializer = CalzadoSerializer(calzado, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        calzado = self.get_object(pk)
        if not calzado:
            return Response({'error': 'Calzado no encontrado.'}, status=status.HTTP_404_NOT_FOUND)
        calzado.activo = False
        calzado.save(update_fields=['activo'])
        return Response({'mensaje': 'Calzado eliminado correctamente.'})

# ============================================================
# CATEGORIAS
# ============================================================
class CategoriaListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        categorias = Categoria.objects.filter(activo=True)
        serializer = CategoriaSerializer(categorias, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = CategoriaSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class CategoriaDetailView(APIView):
    permission_classes = [AllowAny]

    def get_object(self, pk):
        try:
            return Categoria.objects.get(pk=pk, activo=True)
        except Categoria.DoesNotExist:
            return None

    def put(self, request, pk):
        categoria = self.get_object(pk)
        if not categoria:
            return Response({'error': 'Categoría no encontrada.'}, status=status.HTTP_404_NOT_FOUND)
        serializer = CategoriaSerializer(categoria, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        categoria = self.get_object(pk)
        if not categoria:
            return Response({'error': 'Categoría no encontrada.'}, status=status.HTTP_404_NOT_FOUND)
        categoria.activo = False
        categoria.save(update_fields=['activo'])
        return Response({'mensaje': 'Categoría eliminada correctamente.'})

# ============================================================
# PROVEEDORES
# ============================================================
class ProveedorListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        proveedores = Proveedor.objects.filter(activo=True)
        serializer = ProveedorSerializer(proveedores, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = ProveedorSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ProveedorDetailView(APIView):
    permission_classes = [AllowAny]

    def get_object(self, pk):
        try:
            return Proveedor.objects.get(pk=pk, activo=True)
        except Proveedor.DoesNotExist:
            return None

    def put(self, request, pk):
        proveedor = self.get_object(pk)
        if not proveedor:
            return Response({'error': 'Proveedor no encontrado.'}, status=status.HTTP_404_NOT_FOUND)
        serializer = ProveedorSerializer(proveedor, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        proveedor = self.get_object(pk)
        if not proveedor:
            return Response({'error': 'Proveedor no encontrado.'}, status=status.HTTP_404_NOT_FOUND)
        proveedor.activo = False
        proveedor.save(update_fields=['activo'])
        return Response({'mensaje': 'Proveedor eliminado correctamente.'})

# ============================================================
# MOVIMIENTOS
# ============================================================
class MovimientoListView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        movimientos = Movimiento.objects.all().select_related(
            'id_calzado', 'id_tipomovimiento', 'id_usuario'
        ).order_by('-fecha_movimiento')
        serializer = MovimientoSerializer(movimientos, many=True)
        return Response(serializer.data)

class MovimientoEntradaView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            calzado     = Calzado.objects.get(pk=request.data.get('id_calzado'))
            cantidad    = int(request.data.get('cantidad', 0))
            tipo        = TipoMovimiento.objects.get(nombre_tipomovimiento__iexact='Entrada')
            usuario     = Usuario.objects.get(pk=request.data.get('id_usuario'))
            descripcion = request.data.get('descripcion', '')
            fecha       = request.data.get('fecha_movimiento')

            if cantidad <= 0:
                return Response({'error': 'La cantidad debe ser mayor a 0.'}, status=status.HTTP_400_BAD_REQUEST)

            movimiento = Movimiento.objects.create(
                cantidad=cantidad, fecha_movimiento=fecha, descripcion=descripcion,
                id_calzado=calzado, id_tipomovimiento=tipo, id_usuario=usuario,
            )
            calzado.stock_actual += cantidad
            calzado.save(update_fields=['stock_actual'])
            return Response(MovimientoSerializer(movimiento).data, status=status.HTTP_201_CREATED)

        except Calzado.DoesNotExist:
            return Response({'error': 'Calzado no encontrado.'}, status=status.HTTP_404_NOT_FOUND)
        except TipoMovimiento.DoesNotExist:
            return Response({'error': 'Tipo de movimiento no encontrado.'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

class MovimientoSalidaView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        try:
            calzado     = Calzado.objects.get(pk=request.data.get('id_calzado'))
            cantidad    = int(request.data.get('cantidad', 0))
            tipo        = TipoMovimiento.objects.get(nombre_tipomovimiento__iexact='Salida')
            usuario     = Usuario.objects.get(pk=request.data.get('id_usuario'))
            descripcion = request.data.get('descripcion', '')
            fecha       = request.data.get('fecha_movimiento')

            if cantidad <= 0:
                return Response({'error': 'La cantidad debe ser mayor a 0.'}, status=status.HTTP_400_BAD_REQUEST)
            if calzado.stock_actual < cantidad:
                return Response({'error': f'Stock insuficiente. Stock actual: {calzado.stock_actual}'}, status=status.HTTP_400_BAD_REQUEST)

            movimiento = Movimiento.objects.create(
                cantidad=cantidad, fecha_movimiento=fecha, descripcion=descripcion,
                id_calzado=calzado, id_tipomovimiento=tipo, id_usuario=usuario,
            )
            calzado.stock_actual -= cantidad
            calzado.save(update_fields=['stock_actual'])
            return Response(MovimientoSerializer(movimiento).data, status=status.HTTP_201_CREATED)

        except Calzado.DoesNotExist:
            return Response({'error': 'Calzado no encontrado.'}, status=status.HTTP_404_NOT_FOUND)
        except TipoMovimiento.DoesNotExist:
            return Response({'error': 'Tipo de movimiento no encontrado.'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)