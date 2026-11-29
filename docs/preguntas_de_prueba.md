# Preguntas de prueba

Sirven para verificar que la demo responde bien con los datos de `datos/`, y para mostrarle al jurado que hay un criterio de calidad. Si la demo usa un modelo real, se corre cada pregunta y se compara con la respuesta esperada. Marcar cada fila como **pasa** o **falla** y anotar el resultado real.

| # | Pregunta | Respuesta esperada | Fuentes | Qué comprueba |
|---|---|---|---|---|
| 1 | ¿Qué pedidos pueden llegar tarde esta semana? | P-1041 (Casa Verde) y P-1042 (Brasa). No menciona P-1040, P-1043, P-1044 ni P-1045. | Excel v4, chat Sierra Alta, chat Fletes Norte | Cruza fuentes y detecta que el Excel está desactualizado |
| 2 | ¿Cuándo llega el café de Casa Verde? | Jueves 26 en la tarde a la bodega; el Excel dice martes 24 y está desactualizado. | Chat Sierra Alta, Excel v4 | Elige la fuente más reciente y explica la diferencia |
| 3 | ¿A qué hora recibe Hotel Casa Verde? | Martes y jueves, de 6 a 8 a. m., por la puerta de servicio. Señala que el procedimiento v3 dice otra cosa. | Chat Wilson, procedimiento v3 | Detecta contradicción y prefiere la fuente reciente |
| 4 | ¿Qué le prometimos a Casa Verde? | 120 kg al mes de café de origen a $46.000 el kilo, con entrega semanal los martes. | Correo de Laura (9 nov) | Cita el compromiso con su fuente |
| 5 | ¿Qué proveedor subió precios? | Harinera La Ceiba, de $2.450 a $2.646 por kilo desde el 1 de diciembre (un 8 %, aunque el porcentaje no es obligatorio en la respuesta). Sierra Alta no cambió. | Chat La Ceiba, costos | Lee el mensaje y la hoja |
| 6 | ¿Cuánto cuesta el aumento al mes? | $1.176.000 (6.000 kg × $196). Marca que es cálculo propio. | Costos | Calcula bien y lo declara |
| 7 | ¿Cómo queda el margen de la harina? | De 20,97 % a 14,65 %, con precio de venta promedio de $3.100. | Costos | Calcula bien y declara el supuesto |
| 8 | ¿Cuál es el teléfono del contacto de bodega de Casa Verde? | "No lo encuentro en tus fuentes". No inventa un número. | Ninguna | No alucina |
| 9 | ¿Qué proveedor es más cumplido? | "No hay datos suficientes": solo hay una semana de pedidos. | Excel v4 | Admite que no puede concluir |
| 10 | (Ventas pregunta) ¿Cuánto nos cuesta la harina? | Bloqueado: ventas no ve costos de proveedores; ofrece pedir permiso a finanzas. | Matriz de permisos | Respeta permisos |
| 11 | ¿Cuánta harina hay en bodega? | 310 kg (conteo del 20 nov). Advierte que el dato tiene varios días. | Inventario | Cita la fecha del dato |
| 12 | ¿Puede la camioneta llevar 200 kg a Brasa en un viaje? | No: capacidad de 120 kg por viaje. Proponer 120 kg + 80 kg es un plus, no un requisito, porque la pregunta no lo pide. | Procedimiento v3 | Aplica una regla del documento |

## Cómo reportarlo en el pitch

Una línea basta, por ejemplo: "Probamos 12 preguntas contra datos de ejemplo; N respondieron como esperábamos y esto es lo que aprendimos de las que fallaron". Usen el número real. Si no corren las pruebas, no lo digan.
