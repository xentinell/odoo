# Diseño de ampliación: Alertas y Conversión a Servicio (Odoo 19)

## Objetivo
Permitir una **captura temprana** de necesidades de custodia mediante un objeto de negocio tipo **Alerta** (pre-solicitud), donde solo sean obligatorios:

- Fecha programada (`start_datetime`)
- Contacto solicitante (`contact_id`)

Posteriormente, la alerta se podrá **editar y completar** hasta convertirse en un **servicio fincado** con validaciones operativas completas.

---

## Propuesta funcional

### 1) Flujo de negocio propuesto
1. Cliente/usuario crea una **Alerta** con datos mínimos.
2. Tráfico visualiza alertas en **calendario** para planear capacidad.
3. Conforme se conozcan más datos, se actualiza la alerta.
4. Cuando están listos los datos críticos, se ejecuta acción **“Convertir a Servicio”**.
5. El registro cambia de tipo y entra al flujo normal de estados operativos.

> Recomendación: manejar esto en el mismo modelo (`custodia.service`) con un campo `request_type` para minimizar impacto.

### 2) Nuevos estados y tipo de registro
Agregar campo:

- `request_type = selection([('alerta', 'Alerta'), ('servicio', 'Servicio')], default='alerta')`

Ajuste de `state` para distinguir planeación vs operación:

- `borrador_alerta` (opcional)
- `alerta`
- `solicitado`
- `aprobado`
- `asignado`
- `en_ejecucion`
- `finalizado`
- `cancelado`

### 3) Regla de 24 horas mínimas para alertas
Validación de negocio:

- Si `request_type='alerta'`, `start_datetime` debe ser **mayor a now + 24h**.
- Si no cumple, bloquear con mensaje guiado:
  - _“La alerta debe programarse con al menos 24 horas de anticipación. Para servicios urgentes, capture directamente el servicio completo.”_

### 4) Campos obligatorios por etapa
#### En alerta
Obligatorios:
- `contact_id`
- `start_datetime`

Opcionales:
- Carrier, ruta, nivel de seguridad, load_id, etc.

#### En servicio (al convertir)
Obligatorios recomendados:
- `partner_id`
- `contact_id`
- `carrier_id`
- `ruta_id`
- `nivel_seguridad`
- `start_datetime`
- `load_id`

Implementación sugerida:
- Quitar `required=True` duro de campos que deben ser opcionales en alerta.
- Reforzar con `@api.constrains` según `request_type`.

### 5) Conversión Alerta -> Servicio
Acción de servidor `action_convert_to_service()`:
- Valida campos mínimos operativos.
- Cambia `request_type='servicio'` y `state='solicitado'`.
- Registra traza en chatter con fecha/usuario.
- Mantiene mismo folio para continuidad de auditoría.

### 6) Calendario con colores y resumen rápido
Crear vista calendar para `custodia.service` usando `start_datetime`:

- Color por tipo/estado:
  - Alerta: ámbar
  - Servicio solicitado/aprobado/asignado: azul
  - En ejecución: verde
  - Cancelado: gris
  - Finalizado: morado

Tooltip/popover recomendado (campos clave):
- Folio
- Tipo (Alerta/Servicio)
- Cliente
- Contacto
- Fecha/hora
- Ruta (si existe)
- Carrier (si existe)
- Load ID
- Estado

### 7) Control estricto de `load_id` (sin duplicados)
Regla:
- `load_id` único global para alertas y servicios activos.

Implementación en dos capas:
1. SQL constraint parcial si aplica diseño final.
2. `@api.constrains('load_id')` para mensaje amigable con contexto:
   - Mostrar folio existente, fecha programada y estado del registro que ya lo usa.

Mensaje sugerido:
- _“El Load ID ‘X’ ya está registrado en el folio CS-000123 (estado: Alerta/Solicitado, fecha: 2026-03-14 10:00). Debe usar un Load ID único.”_

### 8) Portal: captura mínima amigable
Ajustar formulario portal:
- Marcar visualmente como obligatorios solo `contact_id` y `start_datetime`.
- Sección “Datos opcionales” plegable para no abrumar.
- Botón principal: **Crear alerta**.
- Si el usuario completa todos los campos, permitir creación directa como servicio.

### 9) Seguridad y multi-tenant
Mantener record rules existentes por `partner_id`.
Verificar que en calendario/kanban/lista no se expongan registros de otros clientes.

---

## Propuesta técnica (incremental, bajo riesgo)

### Fase 1 (rápida, mayor impacto)
- Añadir `request_type`.
- Cambiar obligatoriedad de campos para captura temprana.
- Crear constraints de:
  - 24h para alertas
  - unicidad `load_id`
- Acción “Convertir a Servicio”.
- Ajustar formulario backend y portal.

### Fase 2
- Vista de calendario con color por tipo/estado.
- Tooltip enriquecido.
- Filtros guardados: “Solo alertas”, “Servicios por semana”, “Urgentes”.

### Fase 3
- Notificaciones proactivas:
  - actividad automática 48h antes si alerta sigue incompleta
  - recordatorio 24h/12h al planeador

---

## UX recomendado
- Etiquetas claras: “Alerta (pre-solicitud)” vs “Servicio”.
- Mensajes de error accionables y no técnicos.
- Badges de color consistentes entre lista, formulario y calendario.

---

## Riesgos a cuidar
- Registros históricos con campos hoy obligatorios: preparar migración compatible.
- Integraciones externas que asumen `load_id` siempre presente.
- Reportes que filtran solo por `state` (actualizar para incluir `request_type`).

---

## Checklist de implementación
- [ ] Modelo: `request_type`, constraints 24h y unicidad load_id.
- [ ] Estados y botones de transición.
- [ ] Vista formulario: secciones Alerta/Servicio.
- [ ] Vista calendario con colores y popover.
- [ ] Portal: creación de alerta mínima + edición progresiva.
- [ ] Pruebas unitarias de reglas críticas.
- [ ] Pruebas de seguridad multi-tenant.

---

## Conclusión
Tu idea está muy bien planteada para operación real: primero asegurar anticipación (alertas), luego formalizar (servicio). Esto reducirá fricción al capturar, mejorará planeación en calendario y elevará control operativo/auditoría con reglas claras (24h y `load_id` único).
