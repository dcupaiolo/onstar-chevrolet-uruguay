# Origen y sincronización

Esta línea es mantenida por `dcupaiolo/onstar-chevrolet-uruguay` (integración **OnStar Chevrolet Argentina**, dominio `onstar_uy`).

| Origen | Referencia | Qué se tomó |
| --- | --- | --- |
| `dgg006/onstar-chevrolet-uruguay` | `v0.8.3` (`c4be8efe`) | Integración original (MIT). |
| `dcupaiolo/onstar-chevrolet-uruguay` | `v0.8.3-diego.1` (`4da32cbe`) | Sensores de diagnóstico, neumáticos, aceite y volcado. |
| `zeus229/onstar-chevrolet-argentina` | `v0.8.4` (`9c6d08a`) | Arranque remoto, journal durable, sesión estimada, robustez de consultas, clave de firma fuera del paquete. |

Cambios propios sobre `v0.8.4`: `state_class: total_increasing` en `FUEL_USED` (combustible consumido) y `ODO_READ` (kilometraje).

Para sincronizar con zeus229: `git fetch --no-tags` de su repo (solo lectura), revisar los cambios posteriores a `9c6d08a`, y portar cada corrección una sola vez con `git cherry-pick -x` o a mano. Nunca copiar claves ni valores privados a un commit.
