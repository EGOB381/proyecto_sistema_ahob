
#SOFTWARE AHOB - Sistema Integral de Gestión


import os
import re
import uuid
import datetime
from abc import ABC, abstractmethod

#logs del sistema 
LOG_DIR  = "logs"
LOG_FILE = os.path.join(LOG_DIR, "sistema.log")

def _escribir_log(nivel: str, mensaje: str) -> None:
    """Escribe una entrada en el archivo de logs."""
    try:
        os.makedirs(LOG_DIR, exist_ok=True)
        marca = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        linea = f"[{marca}] [{nivel}] {mensaje}\n"
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(linea)
        print(linea.strip())
    except OSError as e:
        print(f"[LOG ERROR] No se pudo escribir en el log: {e}")

def log_info(msg: str)  -> None: _escribir_log("INFO",  msg)
def log_warn(msg: str)  -> None: _escribir_log("WARN",  msg)
def log_error(msg: str) -> None: _escribir_log("ERROR", msg)
def log_event(msg: str) -> None: _escribir_log("EVENTO", msg)



#  Excepciones especificass

class SistemaError(Exception):
    """Excepción base del sistema Software AHOB."""
    pass

class ClienteInvalidoError(SistemaError):
    """Datos de cliente incorrectos o incompletos."""
    pass

class ServicioNoDisponibleError(SistemaError):
    """El servicio solicitado no está disponible."""
    pass

class ReservaInvalidaError(SistemaError):
    """Parámetros de reserva incorrectos."""
    pass

class ParametroFaltanteError(SistemaError):
    """Falta un parámetro obligatorio."""
    pass

class CalculoInconsistenteError(SistemaError):
    """El cálculo de costo produce un resultado inválido."""
    pass

class OperacionNoPermitidaError(SistemaError):
    """Operación no permitida en el estado actual."""
    pass


#CLase abstracta 

class EntidadBase(ABC):
    """Clase abstracta que representa cualquier entidad del sistema."""

    def __init__(self):
        self._id: str = str(uuid.uuid4())[:8].upper()
        self._fecha_creacion: datetime.datetime = datetime.datetime.now()

    @property
    def id(self) -> str:
        return self._id

    @property
    def fecha_creacion(self) -> str:
        return self._fecha_creacion.strftime("%Y-%m-%d %H:%M:%S")

    @abstractmethod
    def describir(self) -> str:
        """Retorna una descripción de la entidad."""
        pass

    @abstractmethod
    def validar(self) -> bool:
        """Valida que la entidad sea consistente."""
        pass

    def __str__(self) -> str:
        return self.describir()


#Clase de cliente
class Cliente(EntidadBase):
    """
    Representa un cliente de Software AHOB.
    Encapsula datos personales con validaciones estrictas.
    """

    def __init__(self, nombre: str, email: str, telefono: str, empresa: str = ""):
        super().__init__()
        self._nombre    = None
        self._email     = None
        self._telefono  = None
        self._empresa   = empresa.strip()
        self._reservas: list = []

        self.nombre   = nombre
        self.email    = email
        self.telefono = telefono

    #propiedades de validacion

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str):
        if not valor or not valor.strip():
            raise ClienteInvalidoError("El nombre no puede estar vaciio.")
        if len(valor.strip()) < 3:
            raise ClienteInvalidoError("El nombre debe tener al menos 3 caracteres.")
        self._nombre = valor.strip().title()

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, valor: str):
        if not valor:
            raise ClienteInvalidoError("El email es obligatorio.")
        patron = r'^[\w\.\+\-]+@[\w\-]+\.[a-zA-Z]{2,}$'
        if not re.match(patron, valor.strip()):
            raise ClienteInvalidoError(f"Email inválido: '{valor}'.")
        self._email = valor.strip().lower()

    @property
    def telefono(self) -> str:
        return self._telefono

    @telefono.setter
    def telefono(self, valor: str):
        if not valor:
            raise ClienteInvalidoError("El teléfono es obligatorio.")
        digitos = re.sub(r'[\s\-\+\(\)]', '', valor)
        if not digitos.isdigit() or len(digitos) < 7:
            raise ClienteInvalidoError(f"Teléfono inválidoo: '{valor}'.")
        self._telefono = valor.strip()

    @property
    def empresa(self) -> str:
        return self._empresa

    @property
    def reservas(self) -> list:
        return list(self._reservas)  # copia defensiva okk

    def agregar_reserva(self, reserva) -> None:
        self._reservas.append(reserva)

    #Metodos abstractos que  implementamos

    def describir(self) -> str:
        emp = f" ({self._empresa})" if self._empresa else ""
        return (f"Cliente [{self._id}] {self._nombre}{emp} | "
                f"{self._email} | Tel: {self._telefono} | "
                f"Reservas: {len(self._reservas)}")

    def validar(self) -> bool:
        return bool(self._nombre and self._email and self._telefono)


#Clase abstracta servicio 

class Servicio(EntidadBase, ABC):
    """ Clase abstracta que representa un servicio ofrecido por Software AHOB.
    Define la interfaz que todos los servicios deben implementar. """

    IMPUESTO_DEFAULT = 0.19  #Referncia el 19% del iva 

    def __init__(self, nombre: str, precio_hora: float, disponible: bool = True):
        super().__init__()
        if not nombre or not nombre.strip():
            raise ParametroFaltanteError("El nombre del servicio es obligatorio.")
        if precio_hora <= 0:
            raise ServicioNoDisponibleError("El precio por hora debe ser mayor a 0.")

        self._nombre       = nombre.strip()
        self._precio_hora  = float(precio_hora)
        self._disponible   = disponible
        self._calificacion = 5.0

    #pRopiedades

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def precio_hora(self) -> float:
        return self._precio_hora

    @property
    def disponible(self) -> bool:
        return self._disponible

    @disponible.setter
    def disponible(self, valor: bool):
        self._disponible = bool(valor)

    @property
    def calificacion(self) -> float:
        return self._calificacion

    #Metodos abstractos

    @abstractmethod
    def calcular_costo(self, horas: float, **kwargs) -> float:
        """Calcula el costo del servicio (polimórficoo)."""
        pass

    @abstractmethod
    def tipo_servicio(self) -> str:
        """Retorna el tipo del servicio."""
        pass

    #Metodo de sobrecarga simulacion 

    def calcular_costo_con_opciones(
        self,
        horas: float,
        con_impuesto: bool = True,
        descuento: float = 0.0,
        participantes: int = 1
    ) -> float:
        """
        Variante sobrecargada del cálculo de costo con opciones.
        Permite aplicar impuesto, descuento y escala por participantes.
        """
        #Validamos con if las condiciones segun la logica del sistema ahob 
        if horas <= 0:
            raise ReservaInvalidaError("La duración debe ser mayor a 0 horas.")
        if not (0.0 <= descuento < 1.0):
            raise CalculoInconsistenteError(f"Descuento inválido: {descuento}. Debe estar entre 0 y 1.")
        if participantes < 1:
            raise ReservaInvalidaError("Debe haber al menos 1 participante.")

        base   = self.calcular_costo(horas, participantes=participantes)
        neto   = base * (1 - descuento)
        total  = neto * (1 + self.IMPUESTO_DEFAULT) if con_impuesto else neto

        if total < 0:
            raise CalculoInconsistenteError("El costo calculado es negativo, verifique los parámetros.")
        return round(total, 2)

    def validar(self) -> bool:
        return self._precio_hora > 0 and bool(self._nombre)

    def describir(self) -> str:
        estado = "Disponible" if self._disponible else "No disponible"
        return (f"[{self.tipo_servicio()}] {self._nombre} | "
                f"${self._precio_hora:.2f}/hr | {estado}")



#Servicios especializados 

class ReservaSala(Servicio):
    """Reserva de salas de reunion o conferencia."""

    CAPACIDAD_MAX = 50

    def __init__(self, nombre: str, precio_hora: float,
                 capacidad: int, equipada: bool = False):
        super().__init__(nombre, precio_hora)
        if capacidad < 1 or capacidad > self.CAPACIDAD_MAX:
            raise ServicioNoDisponibleError(
                f"Capacidad inválida: {capacidad}. Rango: 1-{self.CAPACIDAD_MAX}.")
        self._capacidad = capacidad
        self._equipada  = equipada  #Tv, con proyector sala, etc

    @property
    def capacidad(self) -> int:
        return self._capacidad

    def calcular_costo(self, horas: float, **kwargs) -> float:
        """Costo base; sala equipada tiene recargo del 20%."""
        if horas <= 0:
            raise ReservaInvalidaError("Horas debe ser > 0.")
        recargo = 1.20 if self._equipada else 1.0
        return round(self._precio_hora * horas * recargo, 2)

    def tipo_servicio(self) -> str:
        return "SALA"

    def describir(self) -> str:
        eq = "Equipada" if self._equipada else "Básica"
        return (super().describir() +
                f" | Cap: {self._capacidad} personas | {eq}")


class AlquilerEquipo(Servicio):
    """Alquiler de equipos tecnológicos."""

    EQUIPOS_VALIDOS = {"laptop", "proyector", "camara", "servidor", "tablet", "impresora"}

    def __init__(self, nombre: str, precio_hora: float,
                 tipo_equipo: str, cantidad: int = 1):
        super().__init__(nombre, precio_hora)
        if tipo_equipo.lower() not in self.EQUIPOS_VALIDOS:
            raise ServicioNoDisponibleError(
                f"Equipo '{tipo_equipo}' no disponible. "
                f"Opciones: {', '.join(self.EQUIPOS_VALIDOS)}.")
        if cantidad < 1:
            raise ReservaInvalidaError("La cantidad de equipos debe ser >= 1.")
        self._tipo_equipo = tipo_equipo.lower()
        self._cantidad    = cantidad

    @property
    def tipo_equipo(self) -> str:
        return self._tipo_equipo

    def calcular_costo(self, horas: float, **kwargs) -> float:
        """Costo proporcional a la cantidad de equipos."""
        if horas <= 0:
            raise ReservaInvalidaError("Horas debe ser > 0.")
        cantidad = kwargs.get("cantidad", self._cantidad)
        return round(self._precio_hora * horas * cantidad, 2)

    def tipo_servicio(self) -> str:
        return "EQUIPO"

    def describir(self) -> str:
        return (super().describir() +
                f" | Equipo: {self._tipo_equipo} | Uds: {self._cantidad}")


class AsesoriasEspecializada(Servicio):
    """Asesorías técnicas o de negocio por especialista."""

    ESPECIALIDADES = {
        "software": 1.5,
        "ciberseguridad": 2.0,
        "cloud": 1.8,
        "datos": 1.6,
        "gestion": 1.2,
        "legal": 1.9,
    }

    def __init__(self, nombre: str, precio_hora: float,
                 especialidad: str, nivel_experto: int = 1):
        super().__init__(nombre, precio_hora)
        if especialidad.lower() not in self.ESPECIALIDADES:
            raise ServicioNoDisponibleError(
                f"Especialidad '{especialidad}' no válida. "
                f"Opciones: {', '.join(self.ESPECIALIDADES)}.")
        if not (1 <= nivel_experto <= 3):
            raise ServicioNoDisponibleError("Nivel experto debe ser 1 (junior), 2 (senior) o 3 (lead).")
        self._especialidad  = especialidad.lower()
        self._nivel_experto = nivel_experto

    @property
    def especialidad(self) -> str:
        return self._especialidad

    def calcular_costo(self, horas: float, **kwargs) -> float:
        """
        Costo ajustado por multiplicador de especialidad y nivel del experto.
        Nivel 1 = x1.0 | Nivel 2 = x1.3 | Nivel 3 = x1.6
        """
        if horas <= 0:
            raise ReservaInvalidaError("Horas debe ser > 0.")
        mult_esp   = self.ESPECIALIDADES[self._especialidad]
        mult_nivel = {1: 1.0, 2: 1.3, 3: 1.6}[self._nivel_experto]
        return round(self._precio_hora * horas * mult_esp * mult_nivel, 2)

    def tipo_servicio(self) -> str:
        return "ASESORIA"

    def describir(self) -> str:
        niveles = {1: "Junior", 2: "Senior", 3: "Lead"}
        return (super().describir() +
                f" | Esp: {self._especialidad} | Nivel: {niveles[self._nivel_experto]}")



#Clase reservaa


class EstadoReserva:
    PENDIENTE   = "PENDIENTE"
    CONFIRMADA  = "CONFIRMADA"
    CANCELADA   = "CANCELADA"
    PROCESADA   = "PROCESADA"


class Reserva(EntidadBase):
    """ Integra un Cliente, un Servicio, duracion y estado.
    Gestiona confirmación, cancelación y procesamiento
    con manejo completo de excepciones.
    """

    def __init__(self, cliente: Cliente, servicio: Servicio,
                 horas: float, descuento: float = 0.0,
                 participantes: int = 1, notas: str = ""):
        super().__init__()

        # Validaciones con condicionales 
        if not isinstance(cliente, Cliente):
            raise ReservaInvalidaError("Se requiere un objeto Cliente válido.")
        if not isinstance(servicio, Servicio):
            raise ReservaInvalidaError("Se requiere un objeto Servicio válido.")
        if not servicio.disponible:
            raise ServicioNoDisponibleError(
                f"El servicio '{servicio.nombre}' no está disponible.")
        if horas <= 0:
            raise ReservaInvalidaError("La duración debe ser mayor a 0.")
        if not cliente.validar():
            raise ClienteInvalidoError("El cliente tiene datos incompletos.")

        self._cliente       = cliente
        self._servicio      = servicio
        self._horas         = float(horas)
        self._descuento     = float(descuento)
        self._participantes = int(participantes)
        self._notas         = notas.strip()
        self._estado        = EstadoReserva.PENDIENTE
        self._costo_total   = 0.0
        self._fecha_proceso : datetime.datetime | None = None

        # Registrar en el cliente
        cliente.agregar_reserva(self)
        log_event(f"Reserva {self._id} creada | Cliente: {cliente.nombre} | "
                  f"Servicio: {servicio.nombre} | {horas}h")

    #Propiedades 

    @property
    def estado(self) -> str:
        return self._estado

    @property
    def costo_total(self) -> float:
        return self._costo_total

    @property
    def cliente(self) -> Cliente:
        return self._cliente

    @property
    def servicio(self) -> Servicio:
        return self._servicio

    #Operaciones aplicadas 

    def confirmar(self) -> None:
        """Confirma la reserva si está pendiente."""
        try:
            if self._estado != EstadoReserva.PENDIENTE:
                raise OperacionNoPermitidaError(
                    f"No se puede confirmar una reserva en estado '{self._estado}'.")
            self._estado = EstadoReserva.CONFIRMADA
            log_event(f"Reserva {self._id} CONFIRMADA | Cliente: {self._cliente.nombre}")
        except OperacionNoPermitidaError as e:
            log_error(f"Confirmación fallida [{self._id}]: {e}")
            raise

    def cancelar(self, motivo: str = "Sin motivo") -> None:
        """Cancela la reserva si no ha sido procesada."""
        try:
            if self._estado == EstadoReserva.PROCESADA:
                raise OperacionNoPermitidaError(
                    "No se puede cancelar una reserva ya procesada.")
            if self._estado == EstadoReserva.CANCELADA:
                raise OperacionNoPermitidaError("La reserva ya está cancelada.")
            self._estado = EstadoReserva.CANCELADA
            log_event(f"Reserva {self._id} CANCELADA | Motivo: {motivo}")
        except OperacionNoPermitidaError as e:
            log_error(f"Cancelación fallida [{self._id}]: {e}")
            raise

    def procesar(self) -> float:
        """
        Procesa la reserva: calcula costo y cambia estado a PROCESADA.
        Retorna el costo total.
        """
        try:
            if self._estado != EstadoReserva.CONFIRMADA:
                raise OperacionNoPermitidaError(
                    f"Solo se pueden procesar reservas CONFIRMADAS. "
                    f"Estado actual: '{self._estado}'.")
            try:
                costo = self._servicio.calcular_costo_con_opciones(
                    horas         = self._horas,
                    con_impuesto  = True,
                    descuento     = self._descuento,
                    participantes = self._participantes
                )
            except (ReservaInvalidaError, CalculoInconsistenteError) as e:
                raise CalculoInconsistenteError(
                    f"Error al calcular costo de reserva {self._id}."
                ) from e

            self._costo_total   = costo
            self._estado        = EstadoReserva.PROCESADA
            self._fecha_proceso = datetime.datetime.now()
            log_event(f"Reserva {self._id} PROCESADA | "
                      f"Costo: ${costo:.2f} | Cliente: {self._cliente.nombre}")
            return costo

        except OperacionNoPermitidaError as e:
            log_error(f"Procesamiento fallido [{self._id}]: {e}")
            raise
        except CalculoInconsistenteError as e:
            log_error(f"Cálculo fallido [{self._id}]: {e}")
            raise
        finally:
            log_info(f"Intento de procesamiento de reserva {self._id} finalizado.")

    #Descripcion

    def describir(self) -> str:
        return (
            f"Reserva [{self._id}] | {self._estado}\n"
            f"  Cliente : {self._cliente.nombre}\n"
            f"  Servicio: {self._servicio.nombre} ({self._servicio.tipo_servicio()})\n"
            f"  Duración: {self._horas}h | Participantes: {self._participantes}\n"
            f"  Descuento: {int(self._descuento*100)}% | "
            f"Costo: ${self._costo_total:.2f}"
        )

    def validar(self) -> bool:
        return (self._cliente.validar() and
                self._servicio.validar() and
                self._horas > 0)


#Gestor del sist4ema


class SistemaGestion:
    """
    Controlador principal del sistema Software AHOB.
    Gestiona listas de clientes, servicios y reservas.
    """

    def __init__(self):
        self._clientes : list[Cliente]  = []
        self._servicios: list[Servicio] = []
        self._reservas : list[Reserva]  = []
        log_info("Sistema Software AHOB iniciado.")

    #cLientes 

    def registrar_cliente(self, nombre, email, telefono, empresa="") -> Cliente | None:
        try:
            cliente = Cliente(nombre, email, telefono, empresa)
            self._clientes.append(cliente)
            log_event(f"Cliente registrado: {cliente.describir()}")
            return cliente
        except ClienteInvalidoError as e:
            log_error(f"No se pudo registrar cliente '{nombre}': {e}")
            return None

    #servicios

    def agregar_servicio(self, servicio: Servicio) -> bool:
        try:
            if not isinstance(servicio, Servicio):
                raise ParametroFaltanteError("El parámetro no es un Servicio válido.")
            servicio.validar()
            self._servicios.append(servicio)
            log_event(f"Servicio agregado: {servicio.describir()}")
            return True
        except (ParametroFaltanteError, ServicioNoDisponibleError) as e:
            log_error(f"Servicio no agregado: {e}")
            return False

    #reservas 

    def crear_reserva(self, cliente: Cliente, servicio: Servicio,
                      horas: float, descuento: float = 0.0,
                      participantes: int = 1, notas: str = "") -> Reserva | None:
        try:
            reserva = Reserva(cliente, servicio, horas,
                              descuento, participantes, notas)
            self._reservas.append(reserva)
            return reserva
        except (ReservaInvalidaError, ServicioNoDisponibleError,
                ClienteInvalidoError, ParametroFaltanteError) as e:
            log_error(f"Reserva no creada: {e}")
            return None

    def confirmar_reserva(self, reserva: Reserva) -> bool:
        try:
            reserva.confirmar()
            return True
        except OperacionNoPermitidaError:
            return False

    def procesar_reserva(self, reserva: Reserva) -> float | None:
        try:
            return reserva.procesar()
        except (OperacionNoPermitidaError, CalculoInconsistenteError):
            return None

    def cancelar_reserva(self, reserva: Reserva, motivo: str = "") -> bool:
        try:
            reserva.cancelar(motivo)
            return True
        except OperacionNoPermitidaError:
            return False

    #Reportes

    def reporte_clientes(self):
        print("\n" + "="*60)
        print(f"  CLIENTES REGISTRADOS ({len(self._clientes)})")
        print("="*60)
        for c in self._clientes:
            print(" ", c.describir())

    def reporte_servicios(self):
        print("\n" + "="*60)
        print(f"  SERVICIOS DISPONIBLES ({len(self._servicios)})")
        print("="*60)
        for s in self._servicios:
            print(" ", s.describir())

    def reporte_reservas(self):
        print("\n" + "="*60)
        print(f"  RESERVAS DEL SISTEMA ({len(self._reservas)})")
        print("="*60)
        for r in self._reservas:
            print(r.describir())
            print()

    def resumen_financiero(self):
        total = sum(r.costo_total for r in self._reservas
                    if r.estado == EstadoReserva.PROCESADA)
        procesadas = sum(1 for r in self._reservas
                         if r.estado == EstadoReserva.PROCESADA)
        canceladas = sum(1 for r in self._reservas
                         if r.estado == EstadoReserva.CANCELADA)
        print("\n" + "="*60)
        print("  RESUMEN FINANCIERO")
        print("="*60)
        print(f"  Reservas procesadas : {procesadas}")
        print(f"  Reservas canceladas : {canceladas}")
        print(f"  Ingresos totales    : ${total:,.2f}")
        print("="*60)


#simulacion de operaciones 10

def separador(titulo: str):
    print(f"\n{'─'*60}")
    print(f"  OP: {titulo}")
    print('─'*60)


def main():
    sistema = SistemaGestion()

    #1 Registrar clientes validos
    separador("1  Registro de clientes válidos")
    c1 = sistema.registrar_cliente("Diana Cely",   "diana.cely@gmail.com",  "3001234567", "TecnoCely")
    c2 = sistema.registrar_cliente("Carlos Ruiz", "cruiz@empresa.co",     "6011234567")
    c3 = sistema.registrar_cliente("Elkin Orozco",  "diana@softwareAHOB.com", "3109876543", "AHOB Asociados")

    #2 Registrar cliente con datos invalidoss
    separador("2  Clientes inválidos (se esperan errores)")
    sistema.registrar_cliente("",   "correo@dominio.com", "3001111111")    # nombre vacío
    sistema.registrar_cliente("Lu", "albert@ok.com",       "3001111112")    # nombre corto
    sistema.registrar_cliente("Pedro Gómez", "correo_invalido",  "123")    # email y tel inválidos

    #3 Crear servicios validos
    separador("3 Alta de servicios")
    try:
        sala1     = ReservaSala("Sala Bogotá",         80_000, capacidad=20, equipada=True)
        sala2     = ReservaSala("Sala Medellín",       60_000, capacidad=10, equipada=False)
        equipo1   = AlquilerEquipo("Pack Laptops",     45_000, "laptop",     cantidad=5)
        equipo2   = AlquilerEquipo("Proyector HD",     30_000, "proyector",  cantidad=2)
        asesoria1 = AsesoriasEspecializada("Consultoría Cloud",   120_000, "cloud",          nivel_experto=3)
        asesoria2 = AsesoriasEspecializada("Auditoría Seguridad", 100_000, "ciberseguridad", nivel_experto=2)

        for srv in [sala1, sala2, equipo1, equipo2, asesoria1, asesoria2]:
            sistema.agregar_servicio(srv)
    except (ServicioNoDisponibleError, ParametroFaltanteError) as e:
        log_error(f"Error creando servicio: {e}")

    
    #4 Crear servicio con parametros invalidos
    separador("4  Servicios inválidos (se esperan errores)")
    try:
        ReservaSala("Sala X", -500, capacidad=10)                 # valor del precio negativo
    except ServicioNoDisponibleError as e:
        log_error(f"Servicio inválido: {e}")

    try:
        AlquilerEquipo("Dron", 50_000, "dron")                   # equipo no valido
    except ServicioNoDisponibleError as e:
        log_error(f"Servicio inválido: {e}")

    try:
        AsesoriasEspecializada("Asesoría X", 80_000, "marketing") # especialidad no valida
    except ServicioNoDisponibleError as e:
        log_error(f"Servicio inválido: {e}")
    
    #5 Crear reservas validas
    separador("5  Reservas válidas")
    r1 = sistema.crear_reserva(c1, sala1,     horas=3,  descuento=0.10, participantes=15)
    r2 = sistema.crear_reserva(c2, equipo1,   horas=8,  descuento=0.0,  participantes=5)
    r3 = sistema.crear_reserva(c3, asesoria1, horas=4,  descuento=0.05, participantes=1)
    r4 = sistema.crear_reserva(c1, asesoria2, horas=2,  descuento=0.0,  participantes=2)
    r5 = sistema.crear_reserva(c2, sala2,     horas=1,  descuento=0.0,  participantes=8)

    #6 Reservas inválidas
    separador("6  Reservas inválidas (se esperan errores)")
    sistema.crear_reserva(c1, sala1, horas=-2)        # horas negativass
    sistema.crear_reserva(c1, sala1, horas=0)          # horas cero

    #Servicio no disponible
    try:
        sala_inactiva = ReservaSala("Sala Cerrada", 50_000, 5)
        sala_inactiva.disponible = False
        sistema.crear_reserva(c1, sala_inactiva, horas=2)
    except ServicioNoDisponibleError as e:
        log_error(f"Reserva inválida: {e}")

    
    #7 Confirmar y procesar reservas    
    separador("7  Confirmación y procesamiento")
    for r in [r1, r2, r3, r4, r5]:
        if r:
            sistema.confirmar_reserva(r)
            costo = sistema.procesar_reserva(r)
            if costo:
                print(f"Reserva {r.id} procesada | Costo: ${costo:,.2f}")

    
    #8 intentar procesar reserva sin confirmar
    separador("8  Procesar sin confirmar (se espera error)")
    r6 = sistema.crear_reserva(c3, equipo2, horas=3)
    if r6:
        resultado = sistema.procesar_reserva(r6)   #  falla: equivale a que aun esta pendiente
        if resultado is None:
            print(" Error controlado: no se procesó reserva pendiente.")

    
    #9 Cancelar reserva y luego intentar procesarla
    
    separador("9  Cancelar reserva y reprocesar (se espera error)")
    r7 = sistema.crear_reserva(c2, sala2, horas=2)
    if r7:
        sistema.confirmar_reserva(r7)
        sistema.cancelar_reserva(r7, "El cliente cambió de fecha")
        resultado = sistema.procesar_reserva(r7)    #  falla: esta actualmente CANCELADA
        if resultado is None:
            print("   Error controlado: reserva cancelada no procesable.")
    
    #10 Cálculo de costo con descuento inválido
    
    separador("10 Descuento inválido en cálculo")
    try:
        sala1.calcular_costo_con_opciones(horas=2, descuento=1.5)  # descuento > 100%
    except CalculoInconsistenteError as e:
        log_error(f"Cálculo inválido: {e}")
        print(f"   Error controlado: {e}")

    
    
    #11 aplicamos= try/except/else y try/except/finally
    
    separador("11  try/except/else y try/except/finally")

    # try/except/else
    try:
        cliente_nuevo = Cliente("Aura Joya", "Joya@ok.com", "3009876543")
    except ClienteInvalidoError as e:
        log_error(f"Cliente no creado: {e}")
    else:
        log_event(f"Cliente creado correctamente: {cliente_nuevo.nombre}")
        print(f"   try/else ejecutado: {cliente_nuevo.nombre}")

    # try/except/finally
    reserva_test = None
    try:
        reserva_test = Reserva(c1, sala1, horas=1)
        reserva_test.confirmar()
        costo = reserva_test.procesar()
        print(f"   Reserva test procesada: ${costo:,.2f}")
    except (ReservaInvalidaError, OperacionNoPermitidaError) as e:
        log_error(f"Error en reserva test: {e}")
    finally:
        log_info("Bloque finally ejecutado tras reserva de prueba.")
        print("   Bloque finally ejecutado.")

    
    #Reportes finales 
    sistema.reporte_clientes()
    sistema.reporte_servicios()
    sistema.reporte_reservas()
    sistema.resumen_financiero()
    #se guarda el log 
    print(f"\n  Log guardado en: {os.path.abspath(LOG_FILE)}\n")


if __name__ == "__main__":
    main()
