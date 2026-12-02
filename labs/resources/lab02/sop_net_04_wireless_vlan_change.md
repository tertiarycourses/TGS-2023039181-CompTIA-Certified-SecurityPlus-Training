# SOP-NET-04 - Moving a wireless SSID to a new VLAN (synthetic, Northstar IT)

Owner: IT Infrastructure Manager. Applies to: WLC01 wireless controller, CORE-SW1, FW-DC cluster.

1. Confirm the change request is CAB-approved and the maintenance window has started.
2. Export and save the running configuration of WLC01, CORE-SW1 and FW-DC cluster (backout copies);
   record each file's SHA-256 in the change log.
3. Notify the SOC that the change is starting, with the expected alerts and the end time.
4. Create the new VLAN and firewall interface; add the firewall rules from the approved change request.
5. Re-map the SSID to the new VLAN on WLC01, then restart the WLC01 portal service.
6. Run the agreed verification tests and record each result with its time.
7. If a backout trigger is met, restore the saved configurations and re-run verification.
8. Notify the SOC and service desk of the outcome; attach evidence to the change request.
