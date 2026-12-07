from dependencies.mqtt_functions import start_subscribe_thread
from dependencies.stl_functions import import_all_files_of_type, stl_to_pointcloud, pointcloud_noise, get_datalist
from dependencies import loadConfig

import time
import threading
import logging
import json
import numpy as np
import open3d as o3d

from queue import Empty, Queue
from mqtt_client import MQTTClient, MQTTConfig

IP = loadConfig.return_config_value("ip")
PORT = loadConfig.return_config_value("port")
TRIGGER_TOPIC = loadConfig.return_config_value("listen_topic")
OUTPUT_TOPIC = loadConfig.return_config_value("publish_topic")
CAMERA_POSITION = loadConfig.return_config_value("camera_position")
SUBJECT_POSITION = loadConfig.return_config_value("subject_position")
SCANNER_ACCURACY = loadConfig.return_config_value("scanner_accuracy")

NOISE_LEVEL = (SCANNER_ACCURACY, SCANNER_ACCURACY, SCANNER_ACCURACY)
STL_DIRECTORY = loadConfig.return_config_value("stl_directory") if "stl_directory" in loadConfig.get_config() else "./test/test_stl/"

def _get_camera_direction(cam_position, subject_position):
    v = np.asarray(cam_position, dtype=np.float32) - np.asarray(subject_position, dtype=np.float32)
    norm = np.linalg.norm(v)
    if norm == 0:
        return (0.0, 0.0, 1.0)
    direction = tuple((v / norm).astype(float))
    print(direction)
    return direction

def _display_data(pointcloud):
    '''a helper function that displays the pointcloud data so it can be interpreted and debugged easier
    Args: 
        pointcloud: the pointcloud data, a list of touples containing the x, y and z of each point
        '''
    
    # Open3D visualization expects an Open3D geometry object, not a raw numpy array.
    point_cloud_for_display = o3d.geometry.PointCloud()
    point_cloud_for_display.points = o3d.utility.Vector3dVector(np.asarray(pointcloud, dtype=np.float64))
    try:
        o3d.visualization.draw_geometries([point_cloud_for_display],
                                        zoom=0.3412,
                                        front=[0.4257, -0.2125, -0.8795],
                                        lookat=[2.6172, 2.0475, 1.532],
                                        up=[-0.0694, -0.9768, 0.2024])
    except Exception as draw_error:
        print(f"Visualization skipped: {draw_error}")

def worker_process_function(msg, pointcloud_list, client):
    '''worker function to process incoming messages and trigger STL processing
    Args:
        msg: incoming MQTT message
        pointcloud_list: list of point clouds loaded from STL files
        client: MQTT client for publishing results'''
    try:
        if not pointcloud_list:
            print("No point clouds loaded; ignoring message.")
            return
        
        print(f"Processing message: {msg}")
        # Get random pointcloud from list
        import random
        random_pointcloud = pointcloud_list[random.randint(0, len(pointcloud_list) - 1)]
        # Add noise to pointcloud
        noisy_pointcloud = pointcloud_noise(random_pointcloud, NOISE_LEVEL)

        if msg == "debug":
            _display_data(noisy_pointcloud)
            
        # Publish the full point cloud payload as JSON to avoid NumPy truncating large arrays.
        payload = json.dumps(np.asarray(noisy_pointcloud, dtype=float).tolist())
        print(f"Publishing noisy pointcloud to {OUTPUT_TOPIC}")
        client.publish(OUTPUT_TOPIC, payload)
    except Exception as e:
        print(f"Error in worker_process_function: {e}")

def main():
    config = MQTTConfig(host=IP, port=PORT)
    client = MQTTClient(config)
    client.connect()

    # Load point clouds from STL files at startup
    pointcloud_list = []
    logging.info(f"imported {len(pointcloud_list)} files from directory")

    try:
        import open3d
        stl_files = import_all_files_of_type(STL_DIRECTORY, ".stl")
        for stl_file in stl_files:
            try:
                mesh = open3d.t.io.read_triangle_mesh(stl_file)
                cloud = stl_to_pointcloud(mesh, _get_camera_direction(CAMERA_POSITION, [0,0,0]))
                pointcloud_list.append(cloud)
                print(f"Loaded point cloud from {stl_file}")
            except Exception as e:
                print(f"Error loading {stl_file}: {e}")
    except Exception as e:
        print(f"Error loading STL files: {e}")

    event_queue = Queue()
    stop_event = threading.Event()
    subscribe_thread = start_subscribe_thread(IP, PORT, TRIGGER_TOPIC, event_queue, stop_event)

    try:
        while True:
            time.sleep(0.1)

            try:
                msg = event_queue.get_nowait()
            except Empty:
                continue

            if msg is None:
                print("Received invalid trigger payload; ignoring.")
                continue

            worker_process_function(msg, pointcloud_list, client)

    except KeyboardInterrupt:
        print("Shutting down subscribe listener and exiting.")
    finally:
        stop_event.set()
        if subscribe_thread.is_alive():
            subscribe_thread.join(timeout=2)

if __name__ == "__main__":
    main()