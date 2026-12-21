# Incident RCA: Website Performance Degradation Due to PHP-FPM Worker Exhaustion

## 1. Incident Summary

**Incident Date:** 20 December 2026  
**Affected Service:** Website / PHP Application  
**Web Server:** Nginx  
**Application Runtime:** PHP-FPM  
**Incident Category:** Application Performance Degradation  
**Severity:** To be classified according to the organisation's incident policy  
**Status:** Resolved

A website availability alert was triggered while the website was still responding to some requests. Investigation identified PHP-FPM worker pool exhaustion, with the service reaching its configured maximum of 50 workers.

The incident resulted in application request delays and failed or prematurely terminated requests. The evidence indicates partial service degradation rather than confirmed complete website downtime.

## 2. Technical Environment

- Nginx was running as the web server and reverse proxy.
- Apache HTTPD was inactive and was not serving the website.
- PHP-FPM was responsible for processing PHP application requests.
- PHP-FPM was configured with dynamic process management.
- The configured maximum worker count was 50.

### PHP-FPM Configuration

| Parameter | Configured value |
|---|---:|
| pm | dynamic |
| pm.max_children | 50 |
| pm.start_servers | 5 |
| pm.min_spare_servers | 5 |
| pm.max_spare_servers | 35 |

## 3. Investigation and Findings

### 3.1 PHP-FPM Worker Exhaustion

PHP-FPM logs contained repeated warnings indicating that the worker pool was busy.

The following conditions were observed:

- PHP-FPM reported zero idle workers.
- The pool had 42 active workers and attempted to spawn additional workers.
- The worker count later increased to 47, with zero idle workers.
- PHP-FPM subsequently reported that the `pm.max_children` limit of 50 had been reached.

This confirms that the configured PHP-FPM worker capacity was exhausted during the investigation window.

### 3.2 Nginx Access Log Analysis

Analysis of Nginx access logs for 20 December 2026, between 16:30 and 16:50 UTC, showed 1,514 requests.

| HTTP status | Request count |
|---|---:|
| 200 | 707 |
| 301 | 536 |
| 499 | 241 |
| 404 | 26 |
| 500 | 2 |
| **Total** | **1,512** |

The remaining two requests were not represented in the listed status categories.

The 499 responses indicate that clients closed connections before Nginx completed the responses. This is consistent with possible request delays, although it does not independently prove PHP-FPM was responsible for every such request.

### 3.3 Nginx Error Logs

Nginx error logs contained entries reporting:

`Primary script unknown`

These errors were associated with requests to `/out.php?url=...`.

These indicate PHP script resolution failures for the affected requests and were recorded as an additional application-level issue.

### 3.4 CPU and Memory Analysis

System performance data was reviewed using `sar`.

**CPU observations:**

| Time (UTC) | User CPU | System CPU | Idle CPU |
|---|---:|---:|---:|
| 18:10 | 15.30% | 18.93% | 65.31% |
| 18:20 | 31.19% | 52.24% | 16.46% |
| Average | 23.24% | 35.59% | 40.89% |

CPU utilisation increased significantly during the reviewed period.

**Memory observations:**

| Time (UTC) | Memory used |
|---|---:|
| 18:10 | 14.39% |
| 18:20 | 10.41% |

The available memory data does not indicate memory exhaustion during the reviewed period.

No OOM-killer evidence was found in the logs reviewed.

## 4. Root Cause

The primary confirmed technical finding was PHP-FPM worker pool exhaustion.

The PHP-FPM pool reached its configured maximum of 50 workers, with no idle workers available to process additional requests.

When the available PHP-FPM workers were occupied, incoming PHP requests could experience delays or fail to complete within the client's waiting period. This is consistent with the observed client-closed connections and the website performance alert.

The precise underlying reason for the worker demand, such as slow application requests or increased request concurrency, was not conclusively established by the available evidence.

## 5. Resolution and Recovery

PHP-FPM was restarted at approximately 18:18:10 UTC on 20 December 2026.

The restart was performed to recover the PHP-FPM service and release the exhausted worker pool.

The service was subsequently available for request processing. The restart was the immediate recovery action; it does not by itself establish the underlying reason for the worker exhaustion.

## 6. Additional Observations

- Nginx remained active during the investigation.
- Apache HTTPD was inactive, which was consistent with the Nginx-based web-serving architecture.
- Memory exhaustion was not indicated by the available `sar` data.
- No OOM-killer evidence was identified.
- Nginx recorded `Primary script unknown` errors for specific PHP requests.
- The access log contained 241 HTTP 499 responses in the reviewed 20-minute window.

## 7. Incident Conclusion

The incident was associated with PHP-FPM worker pool saturation. The configured maximum of 50 workers was reached, leaving no idle workers available to process additional PHP requests.

This condition was consistent with the observed website performance degradation and client-terminated requests.

Restarting PHP-FPM restored the worker pool and was the immediate recovery action.

The investigation did not establish memory exhaustion or an OOM event as the cause.

**Evidence limitation:** The investigation notes contain more than one alert timestamp. The access-log and system-performance windows above are reported separately rather than presented as one continuous, fully verified timeline. No backup activity has been identified as a confirmed cause in the evidence included in this report.
