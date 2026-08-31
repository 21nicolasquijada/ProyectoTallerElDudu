"""Horario de atención del taller y utilidades para agendar citas.

Fuente única de la verdad para: la tabla de horarios que se muestra en la web,
la validación del formulario de agendamiento y la generación de bloques horarios.

Datos de ejemplo: reemplazar por los horarios reales del taller.
"""

from datetime import date, datetime, time, timedelta

# weekday() de Python: 0 = lunes ... 6 = domingo.
# Valor: (apertura, cierre) o None si ese día está cerrado.
HORARIO_SEMANA = {
    0: (time(9, 0), time(18, 30)),
    1: (time(9, 0), time(18, 30)),
    2: (time(9, 0), time(18, 30)),
    3: (time(9, 0), time(18, 30)),
    4: (time(9, 0), time(18, 30)),
    5: (time(9, 30), time(14, 0)),
    6: None,
}

# Duración de cada bloque para agendar, en minutos.
SLOT_MINUTOS = 30

# Con cuánta anticipación mínima se puede agendar (para citas del mismo día).
ANTICIPACION_MINIMA = timedelta(hours=2)

# Hasta cuántos días hacia adelante se puede agendar.
DIAS_MAX_ADELANTE = 60

DIAS_ES = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]

# Nombres de día como los espera schema.org (openingHoursSpecification).
DIAS_SCHEMA = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday",
    "Saturday",
    "Sunday",
]


def _bloques(apertura: time, cierre: time) -> list[time]:
    """Lista de horas de inicio de bloque entre apertura y cierre (sin pasar del cierre)."""
    inicio = datetime.combine(date.today(), apertura)
    fin = datetime.combine(date.today(), cierre)
    out = []
    actual = inicio
    while actual + timedelta(minutes=SLOT_MINUTOS) <= fin:
        out.append(actual.time())
        actual += timedelta(minutes=SLOT_MINUTOS)
    return out


def bloques_para_fecha(dia: date) -> list[time]:
    """Bloques horarios disponibles para una fecha (vacío si está cerrado)."""
    rango = HORARIO_SEMANA.get(dia.weekday())
    if not rango:
        return []
    return _bloques(*rango)


def bloques_por_weekday() -> dict[int, list[time]]:
    """Bloques válidos para cada día de la semana (0 = lunes). Para el JS del formulario."""
    return {
        wd: (_bloques(*rango) if rango else [])
        for wd, rango in HORARIO_SEMANA.items()
    }


def todos_los_bloques() -> list[time]:
    """Unión de todos los bloques posibles en la semana, ordenados. Sirve para
    poblar el <select> del formulario; la validación real es por fecha."""
    vistos: set[time] = set()
    for rango in HORARIO_SEMANA.values():
        if rango:
            vistos.update(_bloques(*rango))
    return sorted(vistos)


def esta_cerrado(dia: date) -> bool:
    return HORARIO_SEMANA.get(dia.weekday()) is None


def dentro_del_horario(dia: date, hora: time) -> bool:
    rango = HORARIO_SEMANA.get(dia.weekday())
    if not rango:
        return False
    apertura, cierre = rango
    fin_bloque = (
        datetime.combine(dia, hora) + timedelta(minutes=SLOT_MINUTOS)
    ).time()
    return apertura <= hora and fin_bloque <= cierre


def opening_hours_spec() -> list[dict]:
    """Horario en formato schema.org OpeningHoursSpecification, agrupando días
    contiguos con el mismo rango. Los días cerrados se omiten."""
    spec: list[dict] = []
    i = 0
    while i < 7:
        rango = HORARIO_SEMANA[i]
        j = i
        while j + 1 < 7 and HORARIO_SEMANA[j + 1] == rango:
            j += 1
        if rango is not None:
            apertura, cierre = rango
            spec.append(
                {
                    "@type": "OpeningHoursSpecification",
                    "dayOfWeek": [DIAS_SCHEMA[k] for k in range(i, j + 1)],
                    "opens": f"{apertura:%H:%M}",
                    "closes": f"{cierre:%H:%M}",
                }
            )
        i = j + 1
    return spec


def tabla_horario() -> list[tuple[str, str]]:
    """Representación legible para mostrar en la web, agrupando días con el
    mismo horario en rangos contiguos."""
    filas: list[tuple[str, str]] = []
    i = 0
    while i < 7:
        rango = HORARIO_SEMANA[i]
        j = i
        while j + 1 < 7 and HORARIO_SEMANA[j + 1] == rango:
            j += 1
        etiqueta = DIAS_ES[i] if i == j else f"{DIAS_ES[i]} a {DIAS_ES[j]}"
        if rango is None:
            valor = "Cerrado"
        else:
            valor = f"{rango[0]:%H:%M} – {rango[1]:%H:%M}"
        filas.append((etiqueta, valor))
        i = j + 1
    return filas
