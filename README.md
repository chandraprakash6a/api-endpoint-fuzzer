# api-endpoint-fuzzer

A fast, multi-threaded Python CLI script I built to check web apps and REST APIs for exposed configuration files, debug endpoints, API docs, and unlinked routes.

## Features
- Built-in default wordlist targeting common API routes (`swagger.json`, `graphql`, `actuator/env`, `v1/users`) and sensitive files (`.env`, `.git/config`, `backup.zip`)
- Supports custom wordlists via `--wordlist`
- Concurrent scanning using `ThreadPoolExecutor` (`--threads`)
- Filterable HTTP status codes (`--codes`) with response byte size reporting to spot false positives

## Setup
```bash
git clone [https://github.com/chandraprakash6a/api-endpoint-fuzzer.git](https://github.com/chandraprakash6a/api-endpoint-fuzzer.git)
cd api-endpoint-fuzzer
pip install -r requirements.txt
