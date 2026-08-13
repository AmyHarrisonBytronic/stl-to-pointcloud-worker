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
        # Try different methods to get vertices from the mesh
        cloud = None
        new_cloud = []
        try:
            cloud = mesh.vertex.positions.cpu().numpy()
            print(f"Successfully extracted via vertex.positions")
        except Exception as e:
            print(f"Failed to extract via vertex.positions: {e}")
            raise ValueError("Could not extract vertex positions from mesh")
        
        try:
            for i in range(0, len(cloud)):
                if len(cloud[i]) == 3:
                    new_cloud.append(cloud[i])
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
    
    # Convert to numpy array if needed
    cloud = pointcloud
    
    # Validate noise_level
    if len(noise_level) != 3:
        raise ValueError("noise_level must have exactly 3 values (x, y, z)")
    
    # Create a copy to avoid modifying the original
    noisy_pointcloud = cloud.copy()
    
    # Apply per-axis noise
    for i in range(3):
        noise = np.random.uniform(-noise_level[i], noise_level[i])
        noisy_pointcloud[i] += noise
    
    return noisy_pointcloud

def get_datalist():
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
                cloud = stl_to_pointcloud(mesh)
                noise_levels = (0.5, 0.5, 0.5)  # noise for x, y, z axes
                noisy_cloud = pointcloud_noise(cloud, noise_levels)
                new_files.append(noisy_cloud)
            except Exception as e:
                print(f"Error processing {file}: {e}")

        return new_files
    except Exception as e:
        print(f"Error in main: {e}")
    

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
                noise_levels = (0.5, 0.5, 0.5)  # noise for x, y, z axes
                noisy_cloud = pointcloud_noise(cloud, noise_levels)
                print(noisy_cloud)
            except Exception as e:
                print(f"Error processing {file}: {e}")
    except Exception as e:
        print(f"Error in main: {e}")

if __name__ == "__main__":
    main()