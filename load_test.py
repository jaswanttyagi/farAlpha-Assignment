import urllib.request
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

URL = "http://127.0.0.1:49537/load"


def send_req(number):
    try:
        with urllib.request.urlopen(URL, timeout=60) as response:
            return response.status

    except Exception as err:
        print(f"Request {number} failed: {type(err).__name__}: {err}")
        return None


# keep sending 20 reqq for 90 sec continously
end_time = time.time() + 90
batch = 1

with ThreadPoolExecutor(max_workers=20) as executor:
    while time.time() < end_time:
        futures = [executor.submit(send_req , batch * 20 + i)
                for i in range (20)
                ]
        
        results = [future.result() for future in futures]
        print(f"Batch {batch}: {results.count(200)}/20 successful")
        batch += 1
