from django.db import models

# Create your models here.
# ============================================================
# ROL
# ============================================================
class Rol(models.Model):
    id_rol      = models.AutoField(primary_key=True)
    nombre_rol  = models.CharField(max_length=100, unique=True)
    descripcion = models.CharField(max_length=200)

    class Meta:
        managed  = False
        db_table = 'rol'

    def __str__(self):
        return f"{self.nombre_rol} - {self.descripcion}"


# ============================================================
# USUARIO
# ============================================================
class Usuario(models.Model):
    id_usuario     = models.AutoField(primary_key=True)
    usuario        = models.CharField(max_length=50, unique=True)
    nombre         = models.CharField(max_length=100)
    apellidos      = models.CharField(max_length=100)
    identificacion = models.CharField(max_length=20, unique=True)
    mail           = models.CharField(max_length=150, unique=True)
    fecha_ingreso  = models.DateField()
    password       = models.CharField(max_length=255)
    ultimo_acceso  = models.DateTimeField(blank=True, null=True)
    activo         = models.BooleanField(default=True)
    id_rol         = models.ForeignKey(Rol, on_delete=models.RESTRICT, db_column='id_rol')

    class Meta:
        managed  = False
        db_table = 'usuario'

    def _str_(self):
        return f'{self.nombre} {self.apellidos}'


# ============================================================
# CATEGORIA
# ============================================================
class Categoria(models.Model):
    id_categoria     = models.AutoField(primary_key=True)
    codigo           = models.CharField(unique=True, max_length=50)
    nombre_categoria = models.CharField(max_length=100, unique=True)
    descripcion      = models.CharField(max_length=255, blank=True, null=True)
    fecha_categoria  = models.DateField()
    activo           = models.BooleanField(default=True)

    class Meta:
        managed  = False
        db_table = 'categoria'

    def _str_(self):
        return self.nombre_categoria


# ============================================================
# PROVEEDOR
# ============================================================
class Proveedor(models.Model):
    id_proveedor     = models.AutoField(primary_key=True)
    codigo           = models.CharField(max_length=20, unique=True)
    nombre_proveedor = models.CharField(max_length=150)
    nombre_empresa   = models.CharField(max_length=150)
    mail             = models.CharField(max_length=150, unique=True)
    telefono         = models.CharField(max_length=20, blank=True, null=True)
    ciudad           = models.CharField(max_length=20, blank=True, null=True)
    direccion        = models.CharField(max_length=255, blank=True, null=True)
    fecha_proveedor  = models.DateField()
    activo           = models.BooleanField(default=True)

    class Meta:
        managed  = False
        db_table = 'proveedor'

    def _str_(self):
        return self.nombre_proveedor


# ============================================================
# PRODUCTO
# ============================================================
class Calzado(models.Model):
    id_calzado     = models.AutoField(primary_key=True)
    codigo         = models.CharField(max_length=20, unique=True)
    fecha_calzado  = models.DateField()
    modelo         = models.CharField(max_length=150)
    talla          = models.CharField(max_length=10)
    color          = models.CharField(max_length=50)
    stock_actual   = models.IntegerField(default=0)
    activo         = models.BooleanField(default=True)
    id_categoria   = models.ForeignKey(Categoria, on_delete=models.RESTRICT, db_column='id_categoria')
    id_proveedor   = models.ForeignKey(Proveedor, on_delete=models.RESTRICT, db_column='id_proveedor')

    class Meta:
        managed  = False
        db_table = 'calzado'

    def _str_(self):
        return f'{self.codigo} - {self.modelo} | Talla: {self.talla} | Color: {self.color}'


# ============================================================
# TIPO MOVIMIENTO
# ============================================================
class TipoMovimiento(models.Model):
    id_tipomovimiento     = models.AutoField(primary_key=True)
    nombre_tipomovimiento = models.CharField(max_length=50, unique=True)
    descripcion           = models.CharField(max_length=200)

    class Meta:
        managed  = False
        db_table = 'tipo_movimiento'

    def __str__(self):
        return f"{self.nombre_tipomovimiento} - {self.descripcion}"


# ============================================================
# MOVIMIENTO
# ============================================================
class Movimiento(models.Model):
    id_movimiento     = models.AutoField(primary_key=True)
    cantidad          = models.IntegerField()
    fecha_movimiento  = models.DateField()
    descripcion       = models.CharField(max_length=255, blank=True, null=True)
    id_calzado        = models.ForeignKey(Calzado, on_delete=models.RESTRICT, db_column='id_calzado')
    id_tipomovimiento = models.ForeignKey(TipoMovimiento, on_delete=models.RESTRICT, db_column='id_tipomovimiento')
    id_usuario        = models.ForeignKey(Usuario, on_delete=models.RESTRICT, db_column='id_usuario')

    class Meta:
        managed  = False
        db_table = 'movimiento'

    def _str_(self):
        return f'{self.id_tipomovimiento} - {self.id_producto} | Cantidad: {self.cantidad}'