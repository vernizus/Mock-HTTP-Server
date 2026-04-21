# HTTP Status Code Tester - Testing Lab

## Descripción
Entorno de prueba mejorado para testear diferentes códigos de respuesta HTTP (200, 400, 401, 403, 404, 405) con páginas personalizadas.

## Estructura de archivos
```
servidor prueba/
├── docker-compose.yml      # Configuración del contenedor Docker
├── nginx.conf              # Configuración de Nginx
├── index.html              # Página principal (200 OK)
├── error-400.html          # Página de error 400 (Bad Request)
├── error-401.html          # Página de error 401 (Unauthorized)
├── error-403.html          # Página de error 403 (Forbidden)
├── error-404.html          # Página de error 404 (Not Found)
├── error-405.html          # Página de error 405 (Method Not Allowed)
└── logs/                   # Directorio de logs de Nginx (se crea automáticamente)
```

## Cómo ejecutar

### Opción 1: Con Docker Compose
```bash
docker-compose up -d
```

El servidor estará disponible en: `http://localhost:8080`

### Opción 2: Detener el servidor
```bash
docker-compose down
```

## Códigos HTTP disponibles para testing

| Código | Descripción | URL | Color |
|--------|-------------|-----|-------|
| 200 | OK (Success) | `http://localhost:8080/` | Verde |
| 400 | Bad Request | `http://localhost:8080/400` | Naranja |
| 401 | Unauthorized | `http://localhost:8080/401` | Rojo |
| 403 | Forbidden | `http://localhost:8080/403` | Púrpura |
| 404 | Not Found | `http://localhost:8080/404` | Azul |
| 405 | Method Not Allowed | `http://localhost:8080/405` | Rojo oscuro |

## Cómo testar

### Método 1: Interfaz Web
1. Abre tu navegador en `http://localhost:8080`
2. Haz click en cualquier botón para testar ese error
3. Se abrirá una página personalizada mostrando:
   - El código de error
   - Descripción del error
   - Información detallada
   - Botón para volver al inicio

### Método 2: Línea de comandos (curl)
```bash
# 200 OK
curl -i http://localhost:8080/

# 400 Bad Request
curl -i http://localhost:8080/400

# 401 Unauthorized
curl -i http://localhost:8080/401

# 403 Forbidden
curl -i http://localhost:8080/403

# 404 Not Found
curl -i http://localhost:8080/404

# 405 Method Not Allowed
curl -i http://localhost:8080/405
```

## Monitoreo con Wazuh

Los logs de Nginx se almacenan en:
- `./logs/access.log` - Registro de accesos
- `./logs/error.log` - Registro de errores

Puedes monitoreear estos archivos con Wazuh para:
- Detectar patrones de errores
- Analizar intentos de acceso
- Generar alertas automáticas
- Investigar comportamientos sospechosos

## Configuración Nginx

El archivo `nginx.conf` está configurado para:
- ✓ Servir la página principal en `/`
- ✓ Retornar código de error 400 en `/400`
- ✓ Retornar código de error 401 en `/401`
- ✓ Retornar código de error 403 en `/403`
- ✓ Retornar código de error 404 en `/404`
- ✓ Retornar código de error 405 en `/405`
- ✓ Servir páginas HTML personalizadas para cada error
- ✓ Crear logs con formato combined para Wazuh

## Troubleshooting

### Puerto 8080 ya está en uso
```bash
# Windows - Liberar puerto 8080
netstat -ano | findstr :8080
taskkill /PID <PID> /F

# Linux/Mac
lsof -i :8080
kill -9 <PID>
```

### No se ven los estilos CSS
- Recarga la página (Ctrl+F5 o Cmd+Shift+R)
- Limpia el caché del navegador

### Los logs no se generan
- Verifica que el directorio `logs/` existe
- Asegúrate de que Docker tiene permisos de escritura
- Reinicia el contenedor: `docker-compose restart`

## Mejoras realizadas

✅ Interfaz moderna y responsiva  
✅ Botones interactivos para testar cada error  
✅ Páginas de error personalizadas y coloridas  
✅ Explicaciones detalladas de cada error HTTP  
✅ Información para integración con Wazuh  
✅ Logs optimizados para monitoreo  
✅ Estilos CSS mejorados  
✅ Botones de navegación  

---
**Creado para:** Testing y monitoreo de códigos de error HTTP en Wazuh
# test
# test
