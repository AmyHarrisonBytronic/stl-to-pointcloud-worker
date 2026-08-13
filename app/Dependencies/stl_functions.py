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

def stl_to_pointcloud(mesh):
    '''convert an STL triangle mesh into a point cloud using vertex positions
    Args:
        mesh: an Open3D triangle mesh object
    Returns:
        numpy array of vertex positions (point cloud)'''
    try:
        # Get vertex positions from the mesh
        if hasattr(mesh, 'vertex_attr'):
            # For Open3D 0.13.0+ (tensor format)
            positions_tensor = mesh.vertex_attr['positions']
            # Convert tensor to numpy array
            cloud = positions_tensor.numpy() if hasattr(positions_tensor, 'numpy') else np.asarray(positions_tensor)
        elif hasattr(mesh, 'vertices'):
            # For legacy Open3D versions
            cloud = np.asarray(mesh.vertices)
        else:
            # Fallback
            cloud = np.asarray(mesh.vertex.positions)
        
        # Ensure it's a proper 2D numpy array (N, 3)
        cloud = np.asarray(cloud, dtype=np.float32)
        if cloud.ndim == 1:
            cloud = cloud.reshape(-1, 3)
        
        return cloud
    except Exception as e:
        raise ValueError(f"Failed to extract point cloud from mesh: {e}")

def pointcloud_noise(pointcloud, noise_level):
    '''adds random noise to each point in the cloud based a given noise level
    Args:
        pointcloud: a numpy array or list of points [x, y, z]
        noise_level: a tuple/list of three floats corresponding to the x, y, and z axis noise
    Returns:
        noisy_pointcloud: a numpy array with noise applied to each point'''
    
    # Convert to numpy array if needed
    cloud = np.asarray(pointcloud, dtype=np.float32)
    
    # Handle edge case of 0-dimensional array
    if cloud.ndim == 0:
        raise ValueError("Point cloud is 0-dimensional; cannot add noise")
    
    # Reshape if 1D
    if cloud.ndim == 1:
        cloud = cloud.reshape(-1, 3)
    
    # Ensure it's 2D with 3 columns
    if cloud.ndim != 2 or cloud.shape[1] != 3:
        raise ValueError(f"Point cloud must be Nx3 array, got shape {cloud.shape}")
    
    # Create a copy to avoid modifying the original
    noisy_pointcloud = cloud.copy()
    
    # Ensure noise_level has 3 values
    if len(noise_level) != 3:
        raise ValueError("noise_level must have exactly 3 values (x, y, z)")
    
    # Apply per-axis noise
    num_points = noisy_pointcloud.shape[0]
    for i in range(3):
        noise = np.random.uniform(-noise_level[i], noise_level[i], size=num_points)
        noisy_pointcloud[:, i] += noise
    
    return noisy_pointcloud

def main():
    '''main function to process all STL files in the test directory'''
    try:
        files = import_all_files_of_type(DIRECTORY, TYPE)
        if not files:
            print(f"No {TYPE} files found in {DIRECTORY}")
            return
        
        for file in files:
            try:
                print(f"Processing: {file}")
                mesh = open3d.t.io.read_triangle_mesh(file)
                cloud = stl_to_pointcloud(mesh)
                print(f"Point cloud shape: {cloud.shape}")
                noise_levels = (0.5, 0.5, 0.5)  # noise for x, y, z axes
                noisy_cloud = pointcloud_noise(cloud, noise_levels)
                print(noisy_cloud)
            except Exception as e:
                print(f"Error processing {file}: {e}")
    except Exception as e:
        print(f"Error in main: {e}")

if __name__ == "__main__":
    main()