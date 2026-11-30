# Versión hablada de cada línea de narración (para ElevenLabs): cifras escritas en palabras para que
# la voz las lea bien y para calcular cuánto dura de verdad cada línea.
HABLADO = [
    '¿Cómo se mueve la Ciudad Universitaria?',
    'Somos el Grupo dos. ¿Cómo llegas tú a la U? ¡Hicimos una encuesta para saberlo!',
    'Fase uno, cuotas: cincuenta encuestas por estudiante, por facultad y vinculación.',
    'Fase dos, campo presencial: del seis al dieciséis de octubre, de martes a viernes, hasta las ocho de la noche.',
    'Fase tres, georreferenciación: latitud y longitud de cada origen y destino.',
    'Fase cuatro, expansión en R, con los factores oficiales de la universidad.',
    'Encuestamos a tres mil doscientas veintiún personas, que registraron cinco mil seiscientos cincuenta y seis viajes.',
    'Expandida, la muestra representa a treinta y cinco mil setecientas cuarenta y ocho personas en la sede.',
    'El ochenta coma siete por ciento de la muestra son estudiantes de pregrado: ocho de cada diez encuestados.',
    'El sesenta coma seis por ciento son hombres, el treinta y siete coma dos, mujeres, y el uno coma cinco, personas no binarias o diversas.',
    'El setenta y seis coma cinco por ciento vive en estratos uno, dos y tres; el cuarenta y seis, en estrato tres. Para ellos, el costo del pasaje pesa.',
    'Edad promedio: veinticuatro coma tres años. Veintiuno coma cuatro en pregrado, treinta y nueve coma cinco en administrativos y cuarenta y dos coma siete en docentes.',
    'El treinta y dos coma dos por ciento tiene bicicleta en casa, el cuarenta y cuatro coma dos tiene carro o moto, y el treinta y siete coma uno no tiene ningún vehículo.',
    'Tienen carro el setenta y uno coma siete por ciento de los docentes y el veinticinco coma seis de pregrado; por estrato, del trece coma tres al sesenta y nueve coma uno.',
    'Pico de llegada, de siete a ocho de la mañana: nueve mil quinientas ochenta y cuatro personas, el treinta y uno coma uno por ciento de los ingresos.',
    'Pico de salida, de seis a siete de la noche: cinco mil quinientas sesenta y dos personas, el dieciocho por ciento de las salidas.',
    'La Unal genera sesenta y un mil setecientos treinta y dos viajes en un día hábil, y el martes asiste el noventa coma uno por ciento.',
    '¿Cómo llegamos y salimos de la Unal?',
    'TransMilenio lidera con el cuarenta y cinco coma tres por ciento; le siguen caminata, motocicleta, bicicleta y SITP. El auto conductor llega al cinco coma tres.',
    'Somos más sostenibles que la ciudad: setenta y nueve coma cuatro por ciento de los viajes, frente al sesenta y nueve coma siete de Bogotá Región.',
    'Son sostenibles el ochenta y dos coma nueve por ciento de los viajes de las mujeres y el setenta y seis coma nueve de los hombres. Y el cuarenta y cuatro coma ocho por ciento de los docentes viaja en carro.',
    'Cada trayecto dura en promedio cincuenta y cinco coma tres minutos, y el treinta y tres coma uno por ciento supera la hora.',
    'Por modo, el bus o flota tarda ciento veinte coma dos minutos, TransMilenio setenta coma tres, y la caminata, veintidós coma seis.',
    'Desde la Sabana se tardan ciento cuatro coma dos minutos, frente a cincuenta y uno coma ocho desde Bogotá; y sesenta y ocho coma seis en estratos uno y dos, frente a cincuenta y cinco coma siete en cinco y seis.',
    'Teusaquillo aporta el veinte coma cinco por ciento de los viajes; le siguen Engativá, Suba, Kennedy, Fontibón y Bosa. La distancia promedio es de siete coma siete kilómetros: el treinta y cuatro coma ocho por ciento vive a cinco o menos, y el veintinueve coma seis, a más de diez.',
    'La distancia decide el modo: el setenta y uno coma siete por ciento camina cuando vive a menos de dos kilómetros, y el setenta y cuatro coma siete usa transporte público a más de diez.',
    'El ochenta y seis coma nueve por ciento se mueve a pie dentro del campus, pero el treinta y ocho coma tres desaprueba la iluminación, y el veintiséis coma nueve, la seguridad en accesos y porterías.',
    'Prioridad número uno: senderos peatonales e iluminación, elegida por el cuarenta y seis por ciento. Proponemos cuatro ejes.',
    'Uno, iluminación y género: senderos iluminados y pasos seguros en las calles veintiséis, cuarenta y cinco y cincuenta y tres.',
    'Dos, bici y Bici Run: el treinta y dos coma dos por ciento tiene bici, pero solo el diez coma uno de los viajes es en bici o micromovilidad.',
    'Tres, carpooling y horarios: carro compartido y horarios escalonados para el pico de las siete.',
    'Cuatro, integración regional: tarifa integrada con TransMilenio para quienes vienen desde la Sabana.',
    '¡Muévete seguro, muévete sostenible! Gracias.',
    '',   # créditos: sin voz
]
VELOCIDAD = 1.1   # velocidad recomendada en ElevenLabs
CPS = 15.0 * VELOCIDAD   # caracteres por segundo (≈15 a velocidad 1.0)
MARGEN = 0.6      # segundos de respiro tras cada línea


def segundos(txt):
    return len(txt) / CPS if txt else 0.0
