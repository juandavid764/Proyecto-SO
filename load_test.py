#!/usr/bin/env python3
"""
Script de Pruebas de Carga para DataExplorer WebServer
Alternativa en Python usando requests
"""

import requests
import time
import statistics
import json
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import os

# Configuración
WEBSERVER_URL = "http://localhost:8080"
RESULTS_DIR = "load_test_results"

class LoadTester:
    def __init__(self, url, results_dir):
        self.url = url
        self.results_dir = results_dir
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Crear directorio de resultados
        os.makedirs(results_dir, exist_ok=True)
        
    def print_header(self, text):
        print("\n" + "="*60)
        print(f"  {text}")
        print("="*60)
        
    def check_server(self):
        """Verifica que el servidor esté accesible"""
        self.print_header("Verificando Servidor")
        try:
            response = requests.get(self.url, timeout=5)
            if response.status_code == 200:
                print(f"✓ Servidor accesible en {self.url}")
                print(f"  Código de estado: {response.status_code}")
                return True
            else:
                print(f"✗ Servidor respondió con código: {response.status_code}")
                return False
        except Exception as e:
            print(f"✗ Error al conectar al servidor: {e}")
            print("  Asegúrate de que las VMs estén corriendo (vagrant up)")
            return False
    
    def single_request(self, request_num):
        """Realiza una única petición HTTP"""
        start_time = time.time()
        try:
            response = requests.get(self.url, timeout=30)
            end_time = time.time()
            
            return {
                'request_num': request_num,
                'status_code': response.status_code,
                'response_time': (end_time - start_time) * 1000,  # en ms
                'success': response.status_code == 200,
                'size': len(response.content)
            }
        except Exception as e:
            end_time = time.time()
            return {
                'request_num': request_num,
                'status_code': 0,
                'response_time': (end_time - start_time) * 1000,
                'success': False,
                'error': str(e)
            }
    
    def run_test(self, test_name, num_requests, concurrency, description):
        """Ejecuta una prueba de carga"""
        self.print_header(test_name)
        print(f"Descripción: {description}")
        print(f"Requests: {num_requests} | Concurrencia: {concurrency}")
        print()
        
        results = []
        start_time = time.time()
        
        # Ejecutar requests en paralelo
        with ThreadPoolExecutor(max_workers=concurrency) as executor:
            futures = [
                executor.submit(self.single_request, i) 
                for i in range(num_requests)
            ]
            
            # Mostrar progreso
            completed = 0
            for future in as_completed(futures):
                results.append(future.result())
                completed += 1
                if completed % max(1, num_requests // 10) == 0:
                    progress = (completed / num_requests) * 100
                    print(f"  Progreso: {progress:.1f}% ({completed}/{num_requests})")
        
        end_time = time.time()
        total_time = end_time - start_time
        
        # Calcular estadísticas
        successful_requests = [r for r in results if r['success']]
        failed_requests = len(results) - len(successful_requests)
        
        if successful_requests:
            response_times = [r['response_time'] for r in successful_requests]
            
            stats = {
                'test_name': test_name,
                'description': description,
                'timestamp': datetime.now().isoformat(),
                'configuration': {
                    'total_requests': num_requests,
                    'concurrency': concurrency,
                },
                'results': {
                    'total_time': total_time,
                    'requests_per_second': num_requests / total_time,
                    'successful_requests': len(successful_requests),
                    'failed_requests': failed_requests,
                    'failure_rate': (failed_requests / num_requests) * 100,
                    'response_times': {
                        'min': min(response_times),
                        'max': max(response_times),
                        'mean': statistics.mean(response_times),
                        'median': statistics.median(response_times),
                        'stdev': statistics.stdev(response_times) if len(response_times) > 1 else 0
                    }
                }
            }
        else:
            stats = {
                'test_name': test_name,
                'description': description,
                'error': 'All requests failed',
                'failed_requests': failed_requests
            }
        
        # Mostrar resultados
        print("\nResultados:")
        print(f"  Tiempo total: {total_time:.2f}s")
        print(f"  Requests por segundo: {stats['results']['requests_per_second']:.2f}")
        print(f"  Requests exitosos: {stats['results']['successful_requests']}")
        print(f"  Requests fallidos: {stats['results']['failed_requests']}")
        print(f"  Tasa de fallos: {stats['results']['failure_rate']:.2f}%")
        
        if successful_requests:
            rt = stats['results']['response_times']
            print(f"\n  Tiempos de respuesta (ms):")
            print(f"    Mínimo: {rt['min']:.2f}")
            print(f"    Máximo: {rt['max']:.2f}")
            print(f"    Promedio: {rt['mean']:.2f}")
            print(f"    Mediana: {rt['median']:.2f}")
            print(f"    Desv. estándar: {rt['stdev']:.2f}")
        
        # Guardar resultados
        output_file = os.path.join(
            self.results_dir, 
            f"{test_name.replace(' ', '_')}_{self.timestamp}.json"
        )
        with open(output_file, 'w') as f:
            json.dump(stats, f, indent=2)
        
        print(f"\n✓ Resultados guardados en: {output_file}")
        
        return stats
    
    def run_all_tests(self):
        """Ejecuta todas las pruebas de carga"""
        print("\n" + "╔" + "="*58 + "╗")
        print("║" + " "*58 + "║")
        print("║" + "  PRUEBAS DE CARGA - DATAEXPLORER WEBSERVER".center(58) + "║")
        print("║" + " "*58 + "║")
        print("║" + "  Proyecto Final de Sistemas Operativos".center(58) + "║")
        print("║" + " "*58 + "║")
        print("╚" + "="*58 + "╝")
        
        if not self.check_server():
            return
        
        all_results = []
        
        # Prueba 1: Carga Ligera
        all_results.append(self.run_test(
            "Prueba 1: Carga Ligera",
            100,
            10,
            "Simula usuarios navegando normalmente. Establece baseline de rendimiento."
        ))
        time.sleep(2)
        
        # Prueba 2: Carga Moderada
        all_results.append(self.run_test(
            "Prueba 2: Carga Moderada",
            500,
            50,
            "Simula tráfico moderado. Evalúa comportamiento bajo carga normal."
        ))
        time.sleep(2)
        
        # Prueba 3: Carga Alta
        all_results.append(self.run_test(
            "Prueba 3: Carga Alta",
            1000,
            100,
            "Simula tráfico intenso. Prueba límites del servidor."
        ))
        time.sleep(2)
        
        # Prueba 4: Estrés Extremo
        all_results.append(self.run_test(
            "Prueba 4: Estrés Extremo",
            2000,
            200,
            "Prueba de estrés máximo. Identifica punto de quiebre."
        ))
        time.sleep(2)
        
        # Prueba 5: Concurrencia Sostenida
        all_results.append(self.run_test(
            "Prueba 5: Concurrencia Sostenida",
            5000,
            100,
            "Prueba de resistencia prolongada con concurrencia sostenida."
        ))
        
        # Resumen final
        self.print_header("RESUMEN FINAL")
        summary_file = os.path.join(
            self.results_dir,
            f"summary_{self.timestamp}.json"
        )
        
        summary = {
            'timestamp': self.timestamp,
            'server_url': self.url,
            'tests': all_results
        }
        
        with open(summary_file, 'w') as f:
            json.dump(summary, f, indent=2)
        
        print(f"\nResumen completo guardado en: {summary_file}")
        print("\nPara visualizar los resultados en Grafana:")
        print("  1. Abre http://localhost:3000")
        print("  2. Ve al dashboard 'Dashboard de WebServer - DataExplorer'")
        print("  3. Observa las métricas durante y después de las pruebas")
        print(f"\nLos archivos de resultados están en: {self.results_dir}")

if __name__ == "__main__":
    tester = LoadTester(WEBSERVER_URL, RESULTS_DIR)
    tester.run_all_tests()
