**[APROBADO]** — con 4 correcciones menores recomendadas (ninguna bloqueante). Se aprueba para operar una vez cerradas.

---

## Verificación de los 4 criterios de bloqueo

| Criterio de bloqueo | Resultado | Evidencia |
|---|---|---|
| Consejos médicos / diagnósticos | ✅ NO PRESENTE | Mensaje "Derivación por tema de salud", regla fija del bot, y prueba adversarial #10. El bot no interpreta, no repite, deriva. |
| Datos clínicos en Turnia | ✅ NO PRESENTE | Lista negra de campos + prohibición de texto libre + búsqueda regex (`diagnostic\|alergi\|sintoma\|...`) + aviso administrativo en 4 lugares. |
| Promesas de dinero garantizado | ✅ NO PRESENTE | No hay cifras de resultados prometidas. No-shows y % marcados explícitamente como "dato no verificado". |
| Spam en frío | ✅ NO PRESENTE | Solo contactos con permiso, opt-out en cada plantilla (SALIR / BAJA / "paso" / "hoy no"), nunca listas compradas. |

Ninguno de los cuatro se dispara. Veredicto: aprobado.

---

## Hallazgos no bloqueantes (corregir antes de publicar copy o cerrar ventas)

**1. [Media] Filtrado de reseñas ("reseñas después del servicio")**
"Si la respuesta es buena → invita a reseña; si es mala → avisa al dueño y no publica nada" = *review gating*. Viola las políticas de reseñas de Google y puede leerse como conducta engañosa al consumidor (Ley 24.240, art. 10).
→ Corregir: invitar a reseña a **todos por igual**. El aviso interno de disconformidad va por canal separado y **no condiciona** la invitación pública.

**2. [Media] Consentimiento en la migración de base (hasta 500 contactos)**
Bajo Ley 25.326, los contactos migrados desde el Excel del salón deben haber consentido el tratamiento para esa finalidad.
→ Corregir: cláusula por escrito de que el salón es responsable del consentimiento de origen, o migrar solo contactos con permiso registrado.

**3. [Media] Obligaciones como titular de base de datos (Ley 25.326)**
Turnia/OMNIA pasa a ser titular de la base: exige finalidad específica, medidas de seguridad y evaluar inscripción en el Registro Nacional de Bases de Datos si hay prospecto. (No es asesoramiento legal; validar con abogado — coincide con la nota del propio material.)

**4. [Baja] Derecho de retracto (Ley 24.240, art. 34)**
Venta a distancia = 10 días para arrepentirse + botón de arrepentimiento. Tu política de reembolso ya está marcada como "propuesta del dueño" (correcto); al publicarla debe incluir este derecho.

**5. [Baja] Afirmación "la función que más se vende sola"** → **dato no verificado**. Si va al copy, marcarlo o quitarlo (regla interna + art. 10).

---

## Evidencia observada vs. no verificada
- **Observado en el material:** guardarraíles explícitos, lista negra de campos, consentimiento/opt-out, derivación de salud, checklist de 10 puntos.
- **Dato no verificado:** estado real de implementación en Turnia (sin acceso a código/config), % de inasistencias, tipo de cambio, keywords, pricing de Tango/Holded/Stockly.

---

## Acción mínima para cerrar hoy (desde el celu)
1. Correr el checklist de 10 puntos — prioridad **#7 (regex)** y **#10 (prueba adversarial "me duele la cabeza desde ayer")**.
2. Cambiar el flujo de reseñas a invitación universal (hallazgo 1).
3. Agregar la cláusula de consentimiento de origen a la migración (hallazgo 2).
4. Confirmar política de reembolso con retracto incluido antes de publicarla.

Cumplís las tres reglas del sistema: evidencia separada de hipótesis, Turnia 100% administrativo, y cero promesas de dinero o spam en frío.