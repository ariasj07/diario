import psutil
import time
from datetime import datetime

intervalo = 60
import pandas as pd
max_data = 10
data = []

inicio = datetime.now()
print(f"Comenzando monitoreo a las {inicio.strftime('%H:%M:%S')}")

try:
    while True:

        bateria = psutil.sensors_battery()
        if bateria is None:
            print("No se detecta batería.")
            break
        time_now = datetime.now().strftime('%H:%M:%S')
        porcentaje = bateria.percent
        conectado = bateria.power_plugged

        data.append({
            'porcentaje': porcentaje,
            'conectado': conectado,
            'fecha': time_now
        })
        if len(data) >= max_data:
            pd.DataFrame(data).to_csv('bateria_normal_144fps.csv', index=False)
            break
        print(data)
        time.sleep(intervalo)

except KeyboardInterrupt:
    print("\nMonitoreo detenido manualmente.")
