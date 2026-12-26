# Dorker

Dorker runs search-engine dorks against a target domain across several engines at once and collects the results. It is a recon helper: the idea is to find indexed pages, files, and parameters that normal crawling tends to miss.

Dorks are grouped into three levels, from broad to more specific, and you can edit the lists under `config/dorks/` to match how you work.

## Setup

```bash
git clone https://github.com/NavidSec/Dorker.git
cd Dorker
pip install -r requirements.txt
```

Requires Python 3.8+, `requests`, and `beautifulsoup4`.

## Usage

```bash
# basic run, dork level 1
python3 dorker.py -u example.com -l 1 -r 1

# deeper level, more threads, specific engines
python3 dorker.py -u example.com -l 2 -r 1 -t 5 -e google,bing,yahoo

# save results
python3 dorker.py -u example.com -l 1 > results.txt
```

Options:

- `-u`, `--url` — target domain
- `-l`, `--level` — dork level, 1 to 3
- `-r`, `--rate` — rate limit per engine
- `-t`, `--threads` — number of threads
- `-e`, `--engines` — comma-separated engine list

Engines and dork lists are configured in `config/engines.py` and `config/dorks/`.

Search engines rate-limit aggressive querying, so keep the rate reasonable. Only use this on targets you are allowed to test.

## License

Apache-2.0. See [LICENSE](LICENSE).
