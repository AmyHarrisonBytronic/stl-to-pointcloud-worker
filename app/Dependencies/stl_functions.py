import open3d
import os
import numpy as np

DIRECTORY = "C:/Users/AmyHarrison/stl-to-pointcloud-worker/test/test_stl/"
TYPE = ".stl"

def import_all_files_of_type(directory: str, file_type: str):
    '''imports all files in a given directory matching a specified type and returns them as a list
    Args:
        directory: the directory to search in
        file_type: the file type to search for (e.g., '.stl')'''
    if not directory:
        raise ValueError("directory cannot be empty")
    if not file_type:
        raise ValueError("file_type cannot be empty")
    
    matching_files = []
    files = os.listdir(directory)
    for f in files:
        file_path = os.path.join(directory, f)
        if f.endswith(file_type) and os.path.isfile(file_path):
            matching_files.append(file_path)

    return matching_files

def backface_culling(mesh, direction: tuple[float, float, float]):
    '''removes all points associated with triangles that are facing away from the direction of the camera to give more realistic outputs
    obscured triangles will be culled
    Args:
        mesh: the triangle mesh object
        direction: the direction the camera is looking (as a tuple [x, y, z])
    Returns:
        culled_mesh: the mesh with backface-culled vertices'''
    
    # Compute vertex normals if not already computed
    mesh.compute_vertex_normals()
    
    # Get normals as numpy array
    normals = mesh.vertex.normals.cpu().numpy()
    direction_array = np.array(direction, dtype=np.float32)
    
    # Normalize direction vector
    direction_normalized = direction_array / np.linalg.norm(direction_array)
    
    # Calculate dot product between each normal and direction
    # Keep vertices where dot product > 0 (facing toward camera)
    dot_products = np.dot(normals, direction_normalized)
    mask = dot_products > 0
    
    # Filter vertices based on mask
    positions = mesh.vertex.positions.cpu().numpy()
    culled_positions = positions[mask]
    
    return culled_positions

def stl_to_pointcloud(mesh, cam_direction):
    '''convert an STL triangle mesh into a point cloud using vertex positions
    Args:
        mesh: an Open3D triangle mesh object
    Returns:
        numpy array of vertex positions (point cloud)'''
    try:
        # Try different methods to get vertices from the mesh
        cloud = None
        new_cloud = []
        try:
            cloud = mesh.vertex.positions.cpu().numpy()
            culled = backface_culling(mesh, cam_direction)
            print(f"Successfully extracted via vertex.positions")
        except Exception as e:
            print(f"Failed to extract via vertex.positions: {e}")
            raise ValueError("Could not extract vertex positions from mesh")
        
        try:
            for i in range(0, len(culled)):
                new_cloud.append(culled[i])
        except Exception as e:
            raise ValueError(f"didnt work bro: {e}")
        
        return new_cloud
    except Exception as e:
        raise ValueError(f"Failed to extract point cloud from mesh: {e}")

def pointcloud_noise(pointcloud, noise_level):
    '''adds random noise to each point in the cloud based a given noise level
    Args:
        pointcloud: a numpy array or list of points [x, y, z]
        noise_level: a tuple/list of three floats corresponding to the x, y, and z axis noise
    Returns:
        noisy_pointcloud: a numpy array with noise applied to each point'''
    
    # Convert to numpy array
    cloud = np.asarray(pointcloud, dtype=np.float32)
    
    # Validate noise_level
    if len(noise_level) != 3:
        raise ValueError("noise_level must have exactly 3 values (x, y, z)")
    
    # Create a copy to avoid modifying the original
    noisy_pointcloud = cloud.copy()
    
    # Apply per-axis noise to all points
    for i in range(3):
        noise = np.random.uniform(-noise_level[i], noise_level[i], size=len(noisy_pointcloud))
        noisy_pointcloud[:, i] += noise
    print(noisy_pointcloud)
    return noisy_pointcloud

def get_datalist(cam_direction):
    try:
        files = import_all_files_of_type(DIRECTORY, TYPE)
        new_files = []
        if not files:
            print(f"No {TYPE} files found in {DIRECTORY}")
            return
        
        for file in files:
            try:
                print(f"Processing: {file}")
                mesh = open3d.t.io.read_triangle_mesh(file)
                cloud = stl_to_pointcloud(mesh, cam_direction)
                noise_levels = (0.5, 0.5, 0.5)  # noise for x, y, z axes
                noisy_cloud = pointcloud_noise(cloud, noise_levels)
                new_files.append(noisy_cloud)
            except Exception as e:
                print(f"Error processing {file}: {e}")

        return new_files
    except Exception as e:
        print(f"Error in main: {e}")

if __name__ == "__main__":
    get_datalist()