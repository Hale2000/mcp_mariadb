import os
import glob

# 目标目录
TARGET_DIR = "E:\\Workspace\\embodied\\backend"

# 支持的文件类型
SUPPORTED_EXTENSIONS = ['.java', '.py', '.js', '.ts']

def count_lines_in_file(file_path):
    """统计单个文件的代码行数"""
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
        return len(lines)
    except Exception as e:
        print(f"Error reading {file_path}: {e}")
        return 0

def main():
    print("Searching for test directories in:", TARGET_DIR)
    print("=" * 60)
    
    total_files = 0
    total_lines = 0
    
    # 查找所有包含 test 的目录
    for root, dirs, files in os.walk(TARGET_DIR):
        # 检查当前目录是否包含 test
        if 'test' in dirs:
            test_dir = os.path.join(root, 'test')
            print(f"Found test directory: {test_dir}")
            
            # 统计该 test 目录下的文件
            test_files = 0
            test_lines = 0
            
            for ext in SUPPORTED_EXTENSIONS:
                pattern = os.path.join(test_dir, '**', f'*{ext}')
                for file_path in glob.glob(pattern, recursive=True):
                    lines = count_lines_in_file(file_path)
                    relative_path = os.path.relpath(file_path, test_dir)
                    print(f"  {relative_path}: {lines} lines")
                    test_files += 1
                    test_lines += lines
                    total_files += 1
                    total_lines += lines
            
            if test_files > 0:
                print(f"  Summary: {test_files} files, {test_lines} lines")
            else:
                print(f"  No supported files found")
            print()
    
    print("=" * 60)
    print(f"Total Summary: {total_files} files, {total_lines} lines")
    print("=" * 60)

if __name__ == "__main__":
    main()
