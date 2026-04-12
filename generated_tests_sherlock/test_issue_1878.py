error_code = net_info.get("errorCode")
# ...
elif error_type == "status_code":
    if error_code == r.status_code:
        query_status = QueryStatus.AVAILABLE
    elif not r.status_code >= 300 or r.status_code < 200:
        query_status = QueryStatus.CLAIMED
    else:
        query_status = QueryStatus.AVAILABLE
