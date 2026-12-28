# Stability revision

Dev20 begins the stability-first overhaul. Dev19 CI failed across all six jobs; macOS logs show an obsolete argument-order assertion and skipped web tests. The core installation no longer requires recognition weights or PyTorch; install the recognition extra to enable automatic classification. TripoSR remains a separate backend. CI installs the web extra and runs offline. No release is certified until tests and real reconstruction pass.
