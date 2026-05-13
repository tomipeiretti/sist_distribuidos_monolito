# TP1 — Sistemas Distribuidos  
## Market-Place-Inc (Monolito en FastAPI)

Trabajo práctico orientado a analizar los problemas de un sistema monolítico bajo alta concurrencia, utilizando un caso realista de e-commerce (Market-Place-Inc).

---

## 📌 Objetivo

Construir una versión mínima de un monolito en FastAPI para evidenciar problemas de:

- acoplamiento entre módulos  
- uso compartido de recursos  
- saturación de base de datos  
- degradación bajo carga  



---

## ⚙️ Tecnologías utilizadas

- Python  
- FastAPI  
- MySQL  
- SQLAlchemy (async)  
- aiomysql  
- Locust (test de carga)

---

## 🧩 Estructura del sistema

El sistema está implementado en un único archivo (`main.py`) y contiene los siguientes endpoints:

- `GET /products` → listado de productos  
- `GET /products/{id}` → detalle de producto  
- `POST /orders` → creación de pedido (incluye simulación de pago lento)  
- `GET /health` → health check (sin acceso a DB)

Todos los módulos comparten:

- misma base de datos  
- mismo pool de conexiones  
- mismo proceso de aplicación  

Esto permite observar el acoplamiento entre componentes.

---

## 🚀 Cómo ejecutar

### 1. Crear base de datos

```bash
mysql -u root -p -e "CREATE DATABASE IF NOT EXISTS monolito CHARACTER SET utf8mb4;"
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Ejecutar la aplicación

```bash
uvicorn main:app --reload --port 8000
```

### 4. Acceder a la documentación
```bash
http://localhost:8000/docs
```

## 🧪 Test de carga

Se utilizó Locust para simular carga concurrente.

### Ejecución

```bash
locust -f locustfile.py --headless -u 50 -r 5 --host http://localhost:8000
```

### Configuración

- 50 usuarios concurrentes
- 30% realizan compras (POST /orders)
- 70% navegan catálogo (GET /products)

## 🤖 IA Log
### Uso de IA

La IA fue utilizada como herramienta de apoyo para:

- generación inicial de código
- redacción de contenidos
- validación conceptual

### Prompt Utilizado 

Soy estudiante de Sistemas Distribuidos. Necesito construir en FastAPI una representación 
MÍNIMA del monolito de Market-Place-Inc para entender sus problemas.
El monolito tiene estos módulos en el MISMO archivo main.py:- Catálogo: GET /products, GET /products/{id}- Pedidos: POST /orders (descuenta stock Y llama al servicio de pagos)- Pagos: simular latencia de 3 segundos con asyncio.sleep(3)- Health: GET /health
Todos comparten la misma sesión de base de datos (MySQL con aiomysql).
IMPORTANTE: quiero que el código muestre los PROBLEMAS del monolito, no que los resuelva.
No uses Circuit Breaker, background tasks, ni separación en archivos.
No uses time.sleep, usá asyncio.sleep.
El objetivo es ver cómo el lock de DB durante el pago afecta al catálogo.

### Principales correcciones realizadas
- corregir interpretaciones erróneas del teorema CAP
- adaptar respuestas genéricas al caso específico