import requests
from bs4 import BeautifulSoup
import os

urls = [
    "https://docs.docker.com/engine/daemon/troubleshoot/",
    "https://docs.docker.com/desktop/troubleshoot-and-support/troubleshoot/",
    "https://kubernetes.io/docs/tasks/debug/debug-cluster/",
    "https://kubernetes.io/docs/tasks/debug/debug-application/"
]

os.makedirs("troubleshooting_docs", exist_ok=True)


for url in urls:
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        # extract the documentation page contents
        response = requests.get(url, headers=headers, timeout=15)
        # parse the HTML contents into a text format
        soup = BeautifulSoup(response.text, "html.parser")
        # clean the text for better formatting and understandability
        main_content = soup.find("main")
        text = main_content.get_text(separator="\n", strip=True) if main_content else soup.get_text(separator="\n",strip=True)
        # extract the title of the page from the url
        parts = [p for p in url.strip("/").split("/") if p]
        fname = "-".join(parts[-2:]) + ".txt"
        # create a text file for each page and save the contents into a file named fname.txt
        with open(f"troubleshooting_docs/{fname}", "w", encoding="utf-8") as f:
            f.write(f"Source: {url}\n\n{text}")
        # log the successful extraction and file saving step
        print(f"✅ Saved {fname}")
    except Exception as e:
        # log the unsuccessful extraction step
        print(f"❌ Failed {url}: {e}")



# urls = [
#     "https://docs.docker.com/",
#     "https://www.docker.com/get-started/",
#     "https://github.com/docker/docs",
#     "https://docs.docker.com/desktop/troubleshoot-and-support/troubleshoot/",
#     "https://docs.docker.com/desktop/troubleshoot-and-support/troubleshoot/topics/",
#     "https://docs.docker.com/engine/daemon/troubleshoot/",
#     "https://docs.docker.com/tags/troubleshooting/",
#     "https://kubernetes.io/docs/home/",
#     "https://kubernetes.io/docs/tutorials/kubernetes-basics/",
#     "https://kubernetes.io/docs/setup/",
#     "https://minikube.sigs.k8s.io/docs/start/",
#     "https://github.com/kubernetes/website",
#     "https://kubernetes.io/docs/tasks/debug/debug-cluster/",
#     "https://kubernetes.io/docs/tasks/debug/debug-application/",
#     "https://kubernetes.io/docs/tasks/debug/debug-cluster/troubleshoot-kubectl/",
#     "https://cloud.google.com/kubernetes-engine/docs",
#     "https://docs.aws.amazon.com/eks/"
# ]