import os
import pathlib
import shutil
import requests
import tqdm

dust_dir = os.environ.get("DUST_DIR")
if dust_dir is None:
    dust_dir = os.path.expanduser(os.path.join("~", ".mwdust"))
if not os.path.exists(dust_dir):
    os.mkdir(dust_dir)


def downloader(url, fullfilename, name, test=False):
    """
    url: URL of data file
    fullfilename: full local path
    name: name of the task
    """
    user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
    r = requests.get(
        url,
        stream=True,
        allow_redirects=True,
        verify=True
    )
    if r.status_code == 404:
        raise ConnectionError(f"Cannot find {name} data file at {url}")
    r.raise_for_status()  # Will only raise for 4xx codes
    if not test:
        file_size = int(r.headers.get("Content-Length", 0))
        path = pathlib.Path(fullfilename).expanduser().resolve()
        path.parent.mkdir(parents=True, exist_ok=True)

        # r.raw.read
        with tqdm.tqdm.wrapattr(
            r.raw, "read", total=file_size, desc=f"Download {name}"
        ) as r_raw:
            with path.open("wb") as f:
                shutil.copyfileobj(r_raw, f)


def downloader_with_fallback(urls, fullfilename, name, test=False):
    """
    Like downloader, but tries each URL in urls in turn until one works

    urls: URLs of (copies of) the data file, in order of preference
    fullfilename: full local path
    name: name of the task
    """
    for ii, url in enumerate(urls):
        try:
            return downloader(url, fullfilename, name, test=test)
        except (ConnectionError, requests.RequestException):
            # Builtin ConnectionError: 404 in downloader; RequestException:
            # server cannot be reached or returns another HTTP error
            if ii == len(urls) - 1:
                raise
