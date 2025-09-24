
**Description:**  
Powerful multi-engine search tool for advanced web reconnaissance and intelligent data gathering using custom dorks across multiple search engines.

Dorker is a powerful multi-engine search tool designed for intelligent data gathering and advanced web reconnaissance. Leveraging custom dorking techniques, it uncovers hidden information and resources across the web. With support for 10 major search engines, a flexible dork structure, and multi-threaded execution, Dorker is the ultimate choice for cybersecurity researchers and penetration testers seeking fast, precise, and scalable search automation.  You can personalize it and enjoy it!

---

## 📜 Installation & Setup

Follow these steps to install and run **Dorker**:

### 1. Clone the Repository
```bash
git clone https://github.com/<your-username>/dorker.git
cd dorker
```

### 2. Install Dependencies
Make sure Python 3 is installed. Then run:
```bash
pip3 install -r requirements.txt
```

### 3. Configure Dorks & Engines
Edit the configuration files as needed:
- `config/dorks/dorks-l1.txt`
- `config/dorks/dorks-l2.txt`
- `config/dorks/dorks-l3.txt`
- `config/engines.py`

### 4. Run Dorker
Basic usage:
```bash
python3 dorker.py -u example.com -l 1 -r 1
```

**Options:**
- `-u`, `--url`: Target domain
- `-l`, `--level`: Dork level (1–3)
- `-r`, `--rate`: Rate limit per engine
- `-t`, `--threads`: Number of threads
- `-e`, `--engines`: Comma-separated list of engines

Example:
```bash
python3 dorker.py -u example.com -l 2 -r 1 -t 5 -e google,bing,yahoo
```

### 5. Save Results
Redirect output to a file:
```bash
python3 dorker.py -u example.com -l 1 > results.txt
```

---

## ⚙️ Project Structure

```
dorker/
├── config/
│   ├── dorks/
│   │   ├── dorks-l1.txt
│   │   ├── dorks-l2.txt
│   │   └── dorks-l3.txt
│   └── engines.py
├── dorker.py
└── README.md
```

---

## 🛠 Requirements
- Python 3.8+
- requests
- beautifulsoup4

Install requirements:
```bash
pip3 install -r requirements.txt
```

---

## 📄 License
This project is licensed under the MIT License.
md
