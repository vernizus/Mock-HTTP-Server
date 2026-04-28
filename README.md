# HTTP Status Code Tester

Servidor mock local con arquitectura de **proxy inverso** para probar respuestas HTTP y capturar IPs reales del cliente. Diseñado para integración con Wazuh.

## Stack

| Componente | Tecnología |
|------------|------------|
| Backend | Python 3.11 + Flask + Gunicorn |
| Proxy inverso | Nginx |
| Orquestación | Docker Compose |
| Monitoreo | Wazuh (via logs) |

## Arquitectura

```
Browser / curl
      ↓
localhost:8080 → Nginx (proxy inverso, captura IP real)
      ↓
:5000 → Gunicorn + Flask (lógica de respuesta)
      ↓
./logs/ → Wazuh
```

## Instalación y uso

### Iniciar
```bash
docker-compose up -d
```

Disponible en: `http://localhost:8080`

### Detener
```bash
docker-compose down
```

### Reconstruir tras cambios en app.py
```bash
docker-compose down && docker-compose up -d --build
```

### Ver logs en tiempo real
```bash
docker-compose logs -f nginx
```

## Códigos HTTP disponibles

### 2xx — Success
| Código | Descripción | URL |
|--------|-------------|-----|
| 200 | OK | `/` |
| 201 | Created | `/201` |
| 204 | No Content | `/204` |

### 3xx — Redirection
| Código | Descripción | URL |
|--------|-------------|-----|
| 301 | Moved Permanently | `/301` |
| 302 | Found | `/302` |
| 307 | Temporary Redirect | `/307` |
| 308 | Permanent Redirect | `/308` |

### 4xx — Client Errors
| Código | Descripción | URL |
|--------|-------------|-----|
| 400 | Bad Request | `/400` |
| 401 | Unauthorized | `/401` |
| 403 | Forbidden | `/403` |
| 404 | Not Found | `/404` |
| 405 | Method Not Allowed | `/405` |
| 408 | Request Timeout | `/408` |
| 409 | Conflict | `/409` |
| 410 | Gone | `/410` |
| 422 | Unprocessable Entity | `/422` |
| 429 | Too Many Requests | `/429` |
| 451 | Unavailable For Legal Reasons | `/451` |

### 5xx — Server Errors
| Código | Descripción | URL |
|--------|-------------|-----|
| 500 | Internal Server Error | `/500` |
| 501 | Not Implemented | `/501` |
| 502 | Bad Gateway | `/502` |
| 503 | Service Unavailable | `/503` |
| 504 | Gateway Timeout | `/504` |

### API Endpoints
| Endpoint | Descripción |
|----------|-------------|
| `/ip` | IP real del cliente en JSON |
| `/health` | Health check del servidor |

## Testing con curl

```bash
# Ver IP real del cliente
curl http://localhost:8080/ip

# Health check
curl http://localhost:8080/health

# Probar cualquier código
curl -i http://localhost:8080/429
curl -i http://localhost:8080/503
curl -i http://localhost:8080/204   # sin body

# Ver logs de Nginx en tiempo real
docker-compose logs -f nginx
```

## Integración con Wazuh

Los logs se guardan en `./logs/` (montado desde el contenedor Nginx):

- `access.log` — accesos con IP real del cliente
- `error.log` — errores de Nginx

Formato de log configurado (`wazuh_format`):
```
<IP_REAL> - - [timestamp] "METHOD /path HTTP/1.1" STATUS bytes "-" "User-Agent"
```

Wazuh puede monitorear estos archivos para:
- Detectar patrones de errores (ráfagas de 4xx/5xx)
- Analizar accesos con IP real (no la IP interna del contenedor)
- Generar alertas automáticas por comportamiento anómalo

## Captura de IP real

Nginx pasa la IP real al backend mediante headers:

| Header | Valor |
|--------|-------|
| `X-Real-IP` | IP directa del cliente |
| `X-Forwarded-For` | Cadena completa de proxies |
| `X-Forwarded-Proto` | Protocolo original (http/https) |

El endpoint `/ip` muestra todos estos valores en JSON para verificar que la captura funciona correctamente.

## Troubleshooting

**Contenedores no inician:**
```bash
docker-compose logs
docker-compose down -v && docker-compose up -d --build
```

**Puerto 8080 en uso:**
```bash
# Windows — ver qué proceso lo usa
netstat -ano | findstr :8080
```

**No aparece la IP real en los logs:**
```bash
# Verificar que el header llega al backend
curl http://localhost:8080/ip
# x_real_ip debe mostrar tu IP, no la IP interna del contenedor (172.x.x.x)
```

**Ver estado de los contenedores:**
```bash
docker-compose ps
docker inspect app-wazuh-test
```
