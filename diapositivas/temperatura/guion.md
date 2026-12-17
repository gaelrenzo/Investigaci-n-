# Guion: temperatura interior con piso radiante

Duración objetivo: 15 minutos, unos 90 segundos por diapositiva. Renzo expone 1–5 y Aquiles 6–10.

## 1. Temperatura interior con piso radiante: lo que dicen dos semanas de datos (Renzo, ~1:30)

Buenos días. Presentamos cómo se comporta la temperatura interior de una vivienda de Puno con calefacción por piso radiante. Usamos solo los datos de campo: 1215 lecturas tomadas durante dos semanas de septiembre con el sistema encendido. Vamos a responder tres preguntas: qué variables explican la temperatura interior, dónde se pierde calor y qué conviene hacer. Yo expongo los datos y el modelo; Aquiles, los resultados y las recomendaciones.

## 2. Tres horarios, tres zonas y tres puntos del piso (Renzo, ~1:30)

Este es el sistema: una caldera calienta agua que recorre un serpentín bajo el piso. Medimos en tres horarios por día: madrugada, mediodía y noche. Cada cinco minutos registramos la temperatura del aire, la del globo y la temperatura operativa en tres zonas de la habitación, P1, P2 y P3. También la temperatura del agua que entra al serpentín, la del exterior y la del piso en tres puntos: centro, extremo y junto a la puerta. Son dos tomas de datos, una por semana, con 567 y 648 lecturas.

## 3. Adentro está 6,5 °C más caliente que afuera (Renzo, ~1:30)

Primer resultado. En promedio, la temperatura operativa interior es 6,5 grados mayor que la exterior, con un intervalo de confianza muy estrecho. La diferencia es mayor de madrugada, más de 9 grados, porque afuera hace 2 grados. Pero ojo: aunque la diferencia es grande, en la mañana el interior se queda en 11,7 grados, lejos del confort. En la tarde la diferencia es pequeña porque afuera ya hace calor.

## 4. Top se explica con el agua, el clima, la zona y la hora (Renzo, ~1:30)

Este es el modelo matemático. La temperatura operativa interior depende de la temperatura del agua de entrada, de la exterior, de la zona donde se mide y del horario. Explica el 88 % de la variación con un error típico de 0,9 grados. Aquí está el código: es una regresión en Python con errores de Newey-West, porque las lecturas cada cinco minutos se parecen entre sí y eso infla la significancia si no se corrige. Todo sale significativo menos el término de la tarde.

## 5. El modelo se repite en las dos semanas (Renzo, ~1:30)

Para no depender de un solo ajuste, repetimos el modelo en cada toma de datos. En las dos semanas salen significativos el agua, el clima y la zona, con coeficientes parecidos: la zona P3 está 1,1 grados más caliente que P1 en ambas. Lo que cambia es el horario: la tarde pesa en la primera semana y deja de ser significativa en la segunda. Con esto le paso la palabra a Aquiles, que explica qué significan estos números.

## 6. El clima pesa tres veces más que el agua (Aquiles, ~1:30)

Gracias, Renzo. Para comparar variables con unidades distintas, medimos cuánto cambia la temperatura interior si cada una sube una desviación estándar. Si el exterior sube 5,7 grados, el interior gana 2 grados. Si el agua sube 9,6 grados, el interior gana apenas 0,7. Dicho de otro modo: calentar el agua 10 grados más solo da 0,7 grados adentro. La vivienda sigue mucho más al clima que a la caldera, y eso indica que se está perdiendo calor.

## 7. Junto a la puerta el piso está 9,3 °C más frío (Aquiles, ~1:30)

Aquí está la pérdida. Comparamos los tres puntos del piso en las mismas lecturas. El centro está en 16,6 grados y el extremo en 14,7, pero junto a la puerta el piso baja a 7,3 grados. Son 9,3 grados de diferencia, con un intervalo de 9,1 a 9,5, y se repite en las dos semanas y en los tres horarios. La puerta es el punto más débil de la habitación: por ahí entra el frío o el serpentín no llega a esa zona.

## 8. Solo el 7,4 % de las lecturas llega a 18 °C, el mínimo que recomienda la OMS. (Aquiles, ~1:30)

¿Y el confort? La OMS recomienda al menos 18 grados dentro de la vivienda. Con el sistema encendido, solo el 7,4 % de las lecturas llega a ese valor, y casi todas son de la tarde, cuando ayuda el sol. En la madrugada, ninguna lectura llega: es justo cuando más frío hace afuera y cuando el sistema recién se enciende.

## 9. De lo simple a lo más complejo (Aquiles, ~1:30)

Con estos números, las recomendaciones van de lo simple a lo complejo. Lo más barato es sellar la puerta, con burletes, un umbral y una cortina, porque ahí el piso está 9 grados más frío. También encender antes de las cinco o dejar el sistema en régimen bajo continuo, porque en la madrugada no se llega a 18 grados. Lo más complejo es poner una puerta aislada, revisar si el serpentín llega a esa zona y automatizar la temperatura del agua según el clima. Eso último lo proponemos, pero no lo evaluamos.

## 10. Qué pueden y qué no pueden decir estos datos (Aquiles, ~1:30)

Para cerrar, lo que estos datos no permiten decir. Todo se midió con el sistema encendido, así que no podemos cuantificar cuánto aporta el piso ni si el aislamiento del techo sirve: para eso hacen falta las tomas sin piso y sin aislante. Corregimos la dependencia entre lecturas con Newey-West. Faltan datos del agua en parte de la zona P3, y es una sola vivienda. Este trabajo es independiente de los otros del curso. Gracias; quedamos atentos a sus preguntas.
