import asyncio
import sys
import os

# Add custom_components to path to allow import
sys.path.append(os.path.join(os.path.dirname(__file__), 'custom_components'))

from balaton_water.sensor import BalatonWaterLevelSensor, BalatonWaterTemperatureSensor

async def test_sensors():
    print("Testing Balaton Water Level Sensor...")
    level_sensor = BalatonWaterLevelSensor("Test Balaton")
    await level_sensor.async_update()
    print(f"Level: {level_sensor._attr_native_value} {level_sensor.native_unit_of_measurement}")

    print("\nTesting Balaton Water Temperature Sensor...")
    temp_sensor = BalatonWaterTemperatureSensor("Test Balaton")
    await temp_sensor.async_update()
    print(f"Temperature: {temp_sensor._attr_native_value} {temp_sensor.native_unit_of_measurement}")

if __name__ == "__main__":
    asyncio.run(test_sensors())
