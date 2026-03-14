from strands import tool


@tool
def estimar_costo_lambda(
    invocaciones: int,
    duracion_ms: float,
    memoria_mb: int,
) -> dict:
    """Calcula el costo mensual estimado de AWS Lambda.

    Usa los precios estándar de AWS Lambda:
    - $0.20 por millón de solicitudes
    - $0.0000166667 por GB-segundo de cómputo
    El primer millón de solicitudes y 400,000 GB-segundos son gratuitos cada mes.

    Args:
        invocaciones: Número total de invocaciones por mes.
        duracion_ms: Duración promedio de cada invocación en milisegundos.
        memoria_mb: Memoria asignada a la función en MB (128 a 10240).

    Returns:
        dict con costo_solicitudes, costo_computo, costo_total y desglose en USD.
    """
    PRECIO_POR_MILLON_SOLICITUDES = 0.20
    PRECIO_POR_GB_SEGUNDO = 0.0000166667
    FREE_TIER_SOLICITUDES = 1_000_000
    FREE_TIER_GB_SEGUNDOS = 400_000

    solicitudes_facturables = max(0, invocaciones - FREE_TIER_SOLICITUDES)
    costo_solicitudes = (solicitudes_facturables / 1_000_000) * PRECIO_POR_MILLON_SOLICITUDES

    duracion_s = duracion_ms / 1000
    memoria_gb = memoria_mb / 1024
    gb_segundos_total = invocaciones * duracion_s * memoria_gb
    gb_segundos_facturables = max(0, gb_segundos_total - FREE_TIER_GB_SEGUNDOS)
    costo_computo = gb_segundos_facturables * PRECIO_POR_GB_SEGUNDO

    costo_total = costo_solicitudes + costo_computo

    return {
        "invocaciones": invocaciones,
        "duracion_ms": duracion_ms,
        "memoria_mb": memoria_mb,
        "gb_segundos_total": round(gb_segundos_total, 4),
        "costo_solicitudes_usd": round(costo_solicitudes, 4),
        "costo_computo_usd": round(costo_computo, 4),
        "costo_total_usd": round(costo_total, 4),
        "nota": "Estimación basada en precios estándar us-east-1. No incluye costos de transferencia de datos.",
    }


@tool
def recomendar_arquitectura(caso_de_uso: str) -> dict:
    """Devuelve una arquitectura AWS recomendada según el caso de uso.

    Args:
        caso_de_uso: Tipo de aplicación a construir. Valores válidos:
            - api_rest: API RESTful con backend serverless o contenedores.
            - streaming: Procesamiento de datos en tiempo real.
            - ml_inference: Inferencia de modelos de machine learning.
            - static_web: Sitio web o SPA estático.
            - batch: Procesamiento por lotes de grandes volúmenes de datos.

    Returns:
        dict con servicios recomendados, descripción y buenas prácticas.
    """
    arquitecturas = {
        "api_rest": {
            "titulo": "API REST Serverless",
            "servicios": ["API Gateway", "AWS Lambda", "DynamoDB", "Cognito", "CloudWatch"],
            "descripcion": "Arquitectura serverless escalable para APIs REST. Sin gestión de servidores.",
            "buenas_practicas": [
                "Usa Lambda Powertools para observabilidad",
                "Implementa caché con API Gateway o ElastiCache",
                "Protege endpoints con Cognito o Lambda Authorizers",
            ],
        },
        "streaming": {
            "titulo": "Procesamiento de Streaming en Tiempo Real",
            "servicios": ["Amazon Kinesis Data Streams", "Kinesis Data Firehose", "AWS Lambda", "S3", "OpenSearch Service"],
            "descripcion": "Pipeline de datos en tiempo real para ingestión, procesamiento y análisis de streams.",
            "buenas_practicas": [
                "Dimensiona los shards de Kinesis según el throughput esperado",
                "Usa Firehose para persistencia automática en S3",
                "Monitorea el IteratorAge para detectar retrasos",
            ],
        },
        "ml_inference": {
            "titulo": "Inferencia de Machine Learning",
            "servicios": ["Amazon SageMaker Endpoints", "API Gateway", "Lambda", "S3", "ECR", "CloudWatch"],
            "descripcion": "Arquitectura para servir modelos ML con baja latencia y auto-escalado.",
            "buenas_practicas": [
                "Usa SageMaker Serverless Inference para cargas intermitentes",
                "Considera SageMaker Multi-Model Endpoints para reducir costos",
                "Implementa A/B testing con producción variants",
            ],
        },
        "static_web": {
            "titulo": "Sitio Web Estático / SPA",
            "servicios": ["S3", "CloudFront", "Route 53", "ACM", "WAF"],
            "descripcion": "Hosting de alta disponibilidad y bajo costo para sitios estáticos con CDN global.",
            "buenas_practicas": [
                "Habilita S3 Block Public Access y sirve solo via CloudFront",
                "Configura OAC (Origin Access Control) en CloudFront",
                "Usa invalidaciones de caché en el CI/CD pipeline",
            ],
        },
        "batch": {
            "titulo": "Procesamiento por Lotes",
            "servicios": ["AWS Batch", "S3", "Step Functions", "EventBridge", "SNS", "CloudWatch"],
            "descripcion": "Orquestación de jobs batch con gestión automática de recursos de cómputo.",
            "buenas_practicas": [
                "Usa Spot Instances en AWS Batch para reducir costos hasta un 90%",
                "Orquesta workflows complejos con Step Functions",
                "Programa ejecuciones con EventBridge Scheduler",
            ],
        },
    }

    caso = caso_de_uso.lower().strip()
    if caso not in arquitecturas:
        return {
            "error": f"Caso de uso '{caso_de_uso}' no reconocido.",
            "casos_validos": list(arquitecturas.keys()),
        }

    return arquitecturas[caso]


@tool
def buscar_servicio_aws(categoria: str) -> dict:
    """Lista los principales servicios AWS agrupados por categoría.

    Args:
        categoria: Categoría de servicios a consultar. Valores válidos:
            - compute: Servicios de cómputo (servidores, contenedores, serverless).
            - storage: Almacenamiento de objetos, bloques y archivos.
            - database: Bases de datos relacionales, NoSQL y en memoria.
            - ai: Inteligencia artificial y machine learning.
            - networking: Redes, CDN y conectividad.

    Returns:
        dict con lista de servicios, nombre, descripción y caso de uso principal.
    """
    catalogo = {
        "compute": {
            "categoria": "Cómputo",
            "servicios": [
                {"nombre": "EC2", "descripcion": "Máquinas virtuales escalables en la nube", "uso": "Aplicaciones que requieren control total del SO"},
                {"nombre": "AWS Lambda", "descripcion": "Funciones serverless sin gestión de servidores", "uso": "Lógica de negocio orientada a eventos"},
                {"nombre": "ECS / EKS", "descripcion": "Orquestación de contenedores Docker y Kubernetes", "uso": "Microservicios en contenedores"},
                {"nombre": "AWS Fargate", "descripcion": "Cómputo serverless para contenedores", "uso": "Contenedores sin gestionar instancias EC2"},
                {"nombre": "Elastic Beanstalk", "descripcion": "PaaS para despliegue simplificado de aplicaciones", "uso": "Despliegue rápido sin gestionar infraestructura"},
            ],
        },
        "storage": {
            "categoria": "Almacenamiento",
            "servicios": [
                {"nombre": "S3", "descripcion": "Almacenamiento de objetos altamente duradero (11 nueves)", "uso": "Archivos, backups, data lakes, hosting estático"},
                {"nombre": "EBS", "descripcion": "Volúmenes de bloque de alto rendimiento para EC2", "uso": "Discos persistentes para instancias EC2"},
                {"nombre": "EFS", "descripcion": "Sistema de archivos NFS elástico y compartido", "uso": "Almacenamiento compartido entre múltiples instancias"},
                {"nombre": "S3 Glacier", "descripcion": "Archivado de datos de bajo costo y larga duración", "uso": "Backups y archivos históricos con acceso infrecuente"},
                {"nombre": "AWS Backup", "descripcion": "Servicio centralizado de backup para servicios AWS", "uso": "Políticas de backup unificadas y cumplimiento"},
            ],
        },
        "database": {
            "categoria": "Bases de Datos",
            "servicios": [
                {"nombre": "RDS", "descripcion": "Bases de datos relacionales gestionadas (MySQL, PostgreSQL, etc.)", "uso": "Aplicaciones con datos estructurados y transacciones ACID"},
                {"nombre": "Aurora", "descripcion": "Base de datos relacional compatible con MySQL/PostgreSQL de alto rendimiento", "uso": "Cargas relacionales de alta disponibilidad y escala"},
                {"nombre": "DynamoDB", "descripcion": "Base de datos NoSQL serverless con latencia de milisegundos", "uso": "Aplicaciones de alta escala con acceso por clave"},
                {"nombre": "ElastiCache", "descripcion": "Caché en memoria con Redis o Memcached", "uso": "Reducir latencia y carga en bases de datos"},
                {"nombre": "Amazon Redshift", "descripcion": "Data warehouse columnar para análisis a escala de petabytes", "uso": "Business intelligence y análisis de grandes volúmenes"},
            ],
        },
        "ai": {
            "categoria": "Inteligencia Artificial y ML",
            "servicios": [
                {"nombre": "Amazon Bedrock", "descripcion": "Acceso a modelos fundacionales de IA generativa vía API", "uso": "Aplicaciones de IA generativa sin gestionar infraestructura ML"},
                {"nombre": "SageMaker", "descripcion": "Plataforma completa para construir, entrenar y desplegar modelos ML", "uso": "Ciclo de vida completo de proyectos de machine learning"},
                {"nombre": "Amazon Rekognition", "descripcion": "Análisis de imágenes y video con visión por computadora", "uso": "Detección de objetos, rostros y moderación de contenido"},
                {"nombre": "Amazon Textract", "descripcion": "Extracción de texto y datos de documentos escaneados", "uso": "Automatización de procesamiento de documentos"},
                {"nombre": "Amazon Comprehend", "descripcion": "Procesamiento de lenguaje natural (NLP) gestionado", "uso": "Análisis de sentimientos, entidades y clasificación de texto"},
            ],
        },
        "networking": {
            "categoria": "Redes y Conectividad",
            "servicios": [
                {"nombre": "VPC", "descripcion": "Red privada virtual aislada dentro de AWS", "uso": "Aislar y controlar el tráfico de red de tus recursos"},
                {"nombre": "CloudFront", "descripcion": "CDN global con más de 450 puntos de presencia", "uso": "Distribución de contenido con baja latencia a nivel mundial"},
                {"nombre": "Route 53", "descripcion": "DNS escalable y registro de dominios", "uso": "Gestión de DNS, health checks y enrutamiento de tráfico"},
                {"nombre": "API Gateway", "descripcion": "Creación y gestión de APIs REST, HTTP y WebSocket", "uso": "Punto de entrada para APIs serverless o de microservicios"},
                {"nombre": "AWS Direct Connect", "descripcion": "Conexión de red dedicada entre on-premises y AWS", "uso": "Conectividad privada de alta velocidad y baja latencia"},
            ],
        },
    }

    cat = categoria.lower().strip()
    if cat not in catalogo:
        return {
            "error": f"Categoría '{categoria}' no reconocida.",
            "categorias_validas": list(catalogo.keys()),
        }

    return catalogo[cat]


@tool
def comparar_instancias_ec2(instancia_1: str, instancia_2: str) -> dict:
    """Compara dos tipos de instancia EC2 por vCPUs, RAM y precio aproximado por hora.

    Args:
        instancia_1: Primer tipo de instancia EC2 (ej: t3.micro).
        instancia_2: Segundo tipo de instancia EC2 (ej: t3.small).

    Returns:
        dict con las características de cada instancia y una comparación directa.
    """
    # Datos representativos us-east-1 Linux On-Demand (precios aproximados a 2024)
    CATALOGO = {
        # T3
        "t3.nano":    {"vcpus": 2,  "ram_gb": 0.5,  "precio_hora": 0.0052},
        "t3.micro":   {"vcpus": 2,  "ram_gb": 1.0,  "precio_hora": 0.0104},
        "t3.small":   {"vcpus": 2,  "ram_gb": 2.0,  "precio_hora": 0.0208},
        "t3.medium":  {"vcpus": 2,  "ram_gb": 4.0,  "precio_hora": 0.0416},
        "t3.large":   {"vcpus": 2,  "ram_gb": 8.0,  "precio_hora": 0.0832},
        "t3.xlarge":  {"vcpus": 4,  "ram_gb": 16.0, "precio_hora": 0.1664},
        "t3.2xlarge": {"vcpus": 8,  "ram_gb": 32.0, "precio_hora": 0.3328},
        # T4g
        "t4g.nano":   {"vcpus": 2,  "ram_gb": 0.5,  "precio_hora": 0.0042},
        "t4g.micro":  {"vcpus": 2,  "ram_gb": 1.0,  "precio_hora": 0.0084},
        "t4g.small":  {"vcpus": 2,  "ram_gb": 2.0,  "precio_hora": 0.0168},
        "t4g.medium": {"vcpus": 2,  "ram_gb": 4.0,  "precio_hora": 0.0336},
        "t4g.large":  {"vcpus": 2,  "ram_gb": 8.0,  "precio_hora": 0.0672},
        # M5
        "m5.large":   {"vcpus": 2,  "ram_gb": 8.0,  "precio_hora": 0.096},
        "m5.xlarge":  {"vcpus": 4,  "ram_gb": 16.0, "precio_hora": 0.192},
        "m5.2xlarge": {"vcpus": 8,  "ram_gb": 32.0, "precio_hora": 0.384},
        "m5.4xlarge": {"vcpus": 16, "ram_gb": 64.0, "precio_hora": 0.768},
        # C5
        "c5.large":   {"vcpus": 2,  "ram_gb": 4.0,  "precio_hora": 0.085},
        "c5.xlarge":  {"vcpus": 4,  "ram_gb": 8.0,  "precio_hora": 0.170},
        "c5.2xlarge": {"vcpus": 8,  "ram_gb": 16.0, "precio_hora": 0.340},
        "c5.4xlarge": {"vcpus": 16, "ram_gb": 32.0, "precio_hora": 0.680},
        # R5
        "r5.large":   {"vcpus": 2,  "ram_gb": 16.0, "precio_hora": 0.126},
        "r5.xlarge":  {"vcpus": 4,  "ram_gb": 32.0, "precio_hora": 0.252},
        "r5.2xlarge": {"vcpus": 8,  "ram_gb": 64.0, "precio_hora": 0.504},
    }

    i1 = instancia_1.lower().strip()
    i2 = instancia_2.lower().strip()

    instancias_no_encontradas = [i for i in [i1, i2] if i not in CATALOGO]
    if instancias_no_encontradas:
        return {
            "error": f"Instancia(s) no encontrada(s): {instancias_no_encontradas}",
            "instancias_disponibles": sorted(CATALOGO.keys()),
        }

    d1 = CATALOGO[i1]
    d2 = CATALOGO[i2]

    diferencia_precio = round(d2["precio_hora"] - d1["precio_hora"], 4)
    mas_economica = i1 if d1["precio_hora"] <= d2["precio_hora"] else i2

    return {
        "instancia_1": {
            "tipo": i1,
            "vcpus": d1["vcpus"],
            "ram_gb": d1["ram_gb"],
            "precio_hora_usd": d1["precio_hora"],
            "precio_mes_usd": round(d1["precio_hora"] * 730, 2),
        },
        "instancia_2": {
            "tipo": i2,
            "vcpus": d2["vcpus"],
            "ram_gb": d2["ram_gb"],
            "precio_hora_usd": d2["precio_hora"],
            "precio_mes_usd": round(d2["precio_hora"] * 730, 2),
        },
        "comparacion": {
            "diferencia_precio_hora_usd": abs(diferencia_precio),
            "mas_economica": mas_economica,
            "mismos_vcpus": d1["vcpus"] == d2["vcpus"],
            "diferencia_ram_gb": round(abs(d1["ram_gb"] - d2["ram_gb"]), 1),
        },
        "nota": "Precios aproximados On-Demand Linux en us-east-1. Consulta aws.amazon.com/ec2/pricing para valores exactos.",
    }
