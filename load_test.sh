#!/bin/bash

###############################################################################
# Script de Pruebas de Carga para DataExplorer WebServer
# 
# Este script realiza pruebas de carga progresivas al servidor web
# y genera reportes detallados del rendimiento.
###############################################################################

# Colores para output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuración
WEBSERVER_URL="http://localhost:8080"
RESULTS_DIR="load_test_results"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
REPORT_FILE="${RESULTS_DIR}/report_${TIMESTAMP}.txt"

# Crear directorio de resultados
mkdir -p "$RESULTS_DIR"

###############################################################################
# Funciones
###############################################################################

print_header() {
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}$1${NC}"
    echo -e "${BLUE}========================================${NC}"
}

print_success() {
    echo -e "${GREEN}✓ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

print_error() {
    echo -e "${RED}✗ $1${NC}"
}

check_dependencies() {
    print_header "Verificando Dependencias"
    
    local missing_deps=0
    
    # Verificar Apache Bench
    if ! command -v ab &> /dev/null; then
        print_error "Apache Bench (ab) no está instalado"
        echo "  Instalar con: sudo apt-get install apache2-utils"
        missing_deps=1
    else
        print_success "Apache Bench (ab) instalado"
    fi
    
    # Verificar curl
    if ! command -v curl &> /dev/null; then
        print_error "curl no está instalado"
        echo "  Instalar con: sudo apt-get install curl"
        missing_deps=1
    else
        print_success "curl instalado"
    fi
    
    if [ $missing_deps -eq 1 ]; then
        print_error "Faltan dependencias. Por favor instálalas antes de continuar."
        exit 1
    fi
    
    echo ""
}

check_server() {
    print_header "Verificando Servidor"
    
    if curl -s --head "$WEBSERVER_URL" | head -n 1 | grep "HTTP/1" > /dev/null; then
        print_success "Servidor accesible en $WEBSERVER_URL"
    else
        print_error "No se puede acceder al servidor en $WEBSERVER_URL"
        print_warning "Asegúrate de que las VMs estén corriendo (vagrant up)"
        exit 1
    fi
    
    echo ""
}

run_load_test() {
    local test_name=$1
    local requests=$2
    local concurrency=$3
    local description=$4
    
    print_header "$test_name"
    echo "Descripción: $description"
    echo "Requests: $requests | Concurrencia: $concurrency"
    echo ""
    
    # Archivo de salida para esta prueba
    local output_file="${RESULTS_DIR}/${test_name// /_}_${TIMESTAMP}.txt"
    
    # Ejecutar Apache Bench
    ab -n "$requests" -c "$concurrency" -g "${output_file}.tsv" "$WEBSERVER_URL/" > "$output_file" 2>&1
    
    # Extraer métricas clave
    local requests_per_sec=$(grep "Requests per second:" "$output_file" | awk '{print $4}')
    local time_per_request=$(grep "Time per request:" "$output_file" | grep -m 1 "mean" | awk '{print $4}')
    local transfer_rate=$(grep "Transfer rate:" "$output_file" | awk '{print $3}')
    local failed_requests=$(grep "Failed requests:" "$output_file" | awk '{print $3}')
    
    # Mostrar resultados
    echo "Resultados:"
    echo "  - Requests por segundo: ${requests_per_sec}"
    echo "  - Tiempo por request: ${time_per_request} ms"
    echo "  - Tasa de transferencia: ${transfer_rate} KB/s"
    echo "  - Requests fallidos: ${failed_requests}"
    
    # Guardar en reporte general
    {
        echo "=================================================="
        echo "$test_name - $(date)"
        echo "=================================================="
        echo "Descripción: $description"
        echo "Configuración: $requests requests, $concurrency concurrencia"
        echo ""
        echo "Resultados:"
        echo "  Requests por segundo: ${requests_per_sec}"
        echo "  Tiempo por request: ${time_per_request} ms"
        echo "  Tasa de transferencia: ${transfer_rate} KB/s"
        echo "  Requests fallidos: ${failed_requests}"
        echo ""
        echo "Archivo detallado: $output_file"
        echo ""
    } >> "$REPORT_FILE"
    
    # Verificar si hubo errores
    if [ "$failed_requests" -gt 0 ]; then
        print_warning "Hubo $failed_requests requests fallidos"
    else
        print_success "Prueba completada exitosamente"
    fi
    
    echo ""
    sleep 2
}

generate_summary() {
    print_header "Generando Resumen"
    
    {
        echo "=========================================="
        echo "RESUMEN DE PRUEBAS DE CARGA"
        echo "=========================================="
        echo "Fecha: $(date)"
        echo "Servidor: $WEBSERVER_URL"
        echo ""
        echo "Archivos generados:"
        ls -1 "${RESULTS_DIR}"/*_${TIMESTAMP}*
        echo ""
        echo "=========================================="
    } >> "$REPORT_FILE"
    
    print_success "Reporte guardado en: $REPORT_FILE"
    echo ""
}

###############################################################################
# Ejecución Principal
###############################################################################

# Banner
clear
cat << "EOF"
╔═══════════════════════════════════════════════════════════╗
║                                                           ║
║      PRUEBAS DE CARGA - DATAEXPLORER WEBSERVER           ║
║                                                           ║
║      Proyecto Final de Sistemas Operativos               ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝

EOF

echo "Iniciando pruebas de carga..."
echo "Timestamp: $TIMESTAMP"
echo ""
sleep 2

# Verificaciones
check_dependencies
check_server

# Iniciar reporte
{
    echo "=========================================="
    echo "PRUEBAS DE CARGA - DATAEXPLORER"
    echo "=========================================="
    echo "Inicio: $(date)"
    echo "Servidor: $WEBSERVER_URL"
    echo ""
} > "$REPORT_FILE"

# ============================================
# PRUEBA 1: Carga Ligera
# ============================================
run_load_test \
    "Prueba 1: Carga Ligera" \
    100 \
    10 \
    "Simula usuarios navegando normalmente. Establece baseline de rendimiento."

# ============================================
# PRUEBA 2: Carga Moderada
# ============================================
run_load_test \
    "Prueba 2: Carga Moderada" \
    500 \
    50 \
    "Simula tráfico moderado. Evalúa comportamiento bajo carga normal."

# ============================================
# PRUEBA 3: Carga Alta
# ============================================
run_load_test \
    "Prueba 3: Carga Alta" \
    1000 \
    100 \
    "Simula tráfico intenso. Prueba límites del servidor."

# ============================================
# PRUEBA 4: Estrés Extremo
# ============================================
run_load_test \
    "Prueba 4: Estrés Extremo" \
    2000 \
    200 \
    "Prueba de estrés máximo. Identifica punto de quiebre."

# ============================================
# PRUEBA 5: Concurrencia Sostenida
# ============================================
run_load_test \
    "Prueba 5: Concurrencia Sostenida" \
    5000 \
    100 \
    "Prueba de resistencia prolongada con concurrencia sostenida."

# Generar resumen
generate_summary

# Mostrar reporte
print_header "REPORTE FINAL"
cat "$REPORT_FILE"

print_success "Todas las pruebas completadas!"
echo ""
echo "Para visualizar los resultados en Grafana:"
echo "  1. Abre http://localhost:3000"
echo "  2. Ve al dashboard 'Dashboard de WebServer - DataExplorer'"
echo "  3. Observa las métricas durante y después de las pruebas"
echo ""
echo "Los archivos de resultados están en: $RESULTS_DIR"
echo ""
