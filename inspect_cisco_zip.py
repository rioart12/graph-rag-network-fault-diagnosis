import zipfile
import os

zip_path = r"c:\Users\MyBook Hype AMD\OneDrive\Documents\llm project\CISCO_configs-master.zip"
if os.path.exists(zip_path):
    with zipfile.ZipFile(zip_path, 'r') as z:
        file_list = z.namelist()
        print(f"Total files in CISCO_configs zip: {len(file_list)}")
        print("Sample files:")
        for name in file_list[:20]:
            print(" -", name)
        
        cisco_cfgs = [f for f in file_list if f.endswith(('.cfg', '.txt', '.conf', '.ios', '.config')) or not os.path.splitext(f)[1]]
        print(f"\nConfig-like files: {len(cisco_cfgs)}")
        
        # Read a couple of sample configs
        for sample in [f for f in file_list if f.endswith(('.cfg', '.txt', 'config'))][:3]:
            try:
                content = z.read(sample).decode('utf-8', errors='ignore')
                print(f"\n--- Preview of {sample} ({len(content)} chars) ---")
                print(content[:400])
            except Exception as e:
                print(f"Error reading {sample}: {e}")
else:
    print("CISCO_configs-master.zip not found.")
