from mqtt_client import MQTTClient, MQTTConfig
import threading
import logging
from queue import Queue

def subscribe_listener(ip: str, port: int, trigger_topic: str, result_queue: Queue, stop_event: threading.Event):
    '''listen for MQTT messages on a specified topic and queue them for processing
    Args:
        ip: MQTT broker IP address
        port: MQTT broker port
        trigger_topic: topic to subscribe to
        result_queue: queue to put received messages into
        stop_event: event to signal thread termination'''
    config = MQTTConfig(host=ip, port=port)
    client = MQTTClient(config)
    client.connect()

    def on_message(topic: str, payload: str) -> None:
        # Handler signature used by mqtt_client.MQTTClient.subscribe
        if payload is None:
            logging.warning("Received empty payload")
            return
        try:
            print(f"Capture request received on topic '{topic}': {payload}")
            result_queue.put(payload)
        except Exception as e:
            logging.error(f"Error processing message: {e}")

    try:
        client.subscribe(trigger_topic, on_message)
        # Keep the listener running until stop_event is set
        while not stop_event.is_set():
            threading.Event().wait(0.1)
    except Exception as e:
        logging.error(f"Error in subscribe_listener: {e}")
    finally:
        try:
            client.disconnect()
        except Exception as e:
            logging.error(f"Error disconnecting client: {e}")

def start_subscribe_thread(ip: str, port: int, topic: str, queue: Queue, stop_event: threading.Event) -> threading.Thread:
    thread = threading.Thread(
        target=subscribe_listener,
        args=(ip, port, topic, queue, stop_event),
        daemon=True,
    )
    thread.start()
    return thread