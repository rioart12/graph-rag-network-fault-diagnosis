import zipfile

zip_path = r"c:\Users\MyBook Hype AMD\OneDrive\Documents\llm project\CISCO_configs-master.zip"
with zipfile.ZipFile(zip_path, 'r') as z:
    print(z.read('CISCO_configs-master/README.md').decode('utf-8', errors='ignore'))
