# Data Explorer - Proyecto Sistemas Operativos

Proyecto de monitoreo y análisis de rendimiento de servidor web usando Vagrant, Prometheus y Grafana.

## Descripción

Este proyecto despliega automáticamente una infraestructura de dos máquinas virtuales:
- **Servidor Web**: Ejecuta NGINX con métricas exportadas para monitoreo
- **Monitor**: Ejecuta Prometheus y Grafana para recolección y visualización de métricas

## Requisitos

- VirtualBox
- Vagrant
- Sistema operativo: Windows/Linux/macOS

## Instalación y Uso

1. Clonar o descargar el proyecto

2. Iniciar las máquinas virtuales:
```bash
vagrant up
```

3. Acceder a los servicios:
   - **Servidor Web**: http://localhost:8081
   - **Grafana**: http://localhost:3000 (usuario: `admin`, contraseña: `admin`)
   - **Prometheus**: http://localhost:9090

## Estructura del Proyecto

```
proyecto_final_SO/
├── vagrantfile              # Configuración de VMs
├── server.yml               # Aprovisionamiento del servidor web
├── monitor.yml              # Aprovisionamiento del monitor
├── dashboard-sistema.json   # Dashboard de métricas del sistema
├── dashboard-web.json       # Dashboard de tráfico web
├── load_test.py             # Script de prueba de carga
└── load_test.sh             # Wrapper del script de carga
```

## Dashboards de Grafana

El proyecto incluye dos dashboards preconfigurados:

1. **Dashboard Sistema**: Métricas generales del servidor (CPU, memoria, disco, red)
2. **Dashboard Tráfico Web**: Métricas específicas del servidor NGINX

Los dashboards se importan automáticamente al desplegar las máquinas virtuales.

## Prueba de Carga

Para ejecutar la prueba de carga contra el servidor:

```bash
python load_test.py
```

O usando el script bash:
```bash
bash load_test.sh
```

## Comandos Útiles

```bash
# Ver estado de las VMs
vagrant status

# Conectarse a una VM
vagrant ssh servidor
vagrant ssh monitor

# Reiniciar VMs
vagrant reload

# Detener VMs
vagrant halt

# Eliminar VMs
vagrant destroy
```

## Puertos

| Servicio | Puerto Host | Puerto Guest |
|----------|-------------|--------------|
| NGINX | 8081 | 80 |
| Grafana | 3000 | 3000 |
| Prometheus | 9090 | 9090 |

## Autores

- Sebastián Medina
- Juan David Trujillo

## Curso

Sistemas Operativos - Universidad Autónoma de Occidente
