from mwdust import download_all

def test_download():
    download_all(test=True)
    return None

def test_downloader_with_fallback(tmp_path):
    # Falls back on the next URL when one cannot be reached or is a 404
    import pytest
    import requests
    from mwdust.util.download import downloader_with_fallback
    unreachable= "http://127.0.0.1:1/nothing-here" # refused at once
    missing= "https://github.com/jobovy/mwdust/this-does-not-exist"
    works= "https://raw.githubusercontent.com/jobovy/mwdust/main/LICENSE"
    out= tmp_path / "LICENSE"
    downloader_with_fallback([unreachable,missing,works],str(out),"fallback test")
    assert out.stat().st_size > 0, "Fallback download did not write a file"
    # Raises the last error when no URL works
    with pytest.raises(ConnectionError):
        downloader_with_fallback([unreachable,missing],str(out),"fallback test")
    with pytest.raises(requests.RequestException):
        downloader_with_fallback([missing,unreachable],str(out),"fallback test")
    return None
