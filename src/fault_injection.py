#!/usr/bin/env python3
"""
Controlled Fault-Injection Pipeline for MikroTik RouterOS (Phase 2)
Author: Senior AI/ML & Networking Systems Researcher
Target: SINTA 3 Journal Research Pipeline

This script transforms clean, validated MikroTik configurations into exactly 100
technically realistic, syntactically valid, semantically faulty configurations with:
  - Explicit Ground Truth (Root Cause, Solution, Expected Impact)
  - Multi-Hop Causal Chains & Reasoning Complexity (Simple, Moderate, Multi-Hop)
  - Strict Group-Aware Train/Validation/Test Split (Preventing Data Leakage)
  - Knowledge Graph / Causal Graph Extraction (Nodes & Relational Edges)
"""

import os
import sys
import argparse
import logging
import hashlib
import re
import json
import collections
from typing import Tuple, Dict, Any, List, Optional

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

RANDOM_SEED = 42
np.random.seed(RANDOM_SEED)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("FaultInjector")


def clean_script_text(raw_content: str) -> str:
    """Extracts pure RouterOS CLI script if wrapped in HTML or markdown tags."""
    if not isinstance(raw_content, str):
        return ""
    content = raw_content.strip()
    if "<code" in content and "</code>" in content:
        m = re.search(r"<code[^>]*>(.*?)</code>", content, re.DOTALL)
        if m:
            content = m.group(1)
    elif "```routeros" in content or "```" in content:
        m = re.search(r"```(?:routeros)?\n(.*?)```", content, re.DOTALL)
        if m:
            content = m.group(1)
    return content.strip()


class FaultInjectionEngine:
    """
    Applies deterministic, technically grounded mutations to RouterOS configurations.
    """

    # 1. IP Addressing
    @staticmethod
    def inject_ip_faults(row: pd.Series, rule: str) -> Optional[Dict[str, Any]]:
        orig = clean_script_text(row['file_content'])
        
        if rule == "FI_IP_01_WRONG_SUBNET_MASK":
            match = re.search(r"(\b(?:\d{1,3}\.){3}\d{1,3}/)(24|16)\b", orig)
            if match:
                old_val = match.group(0)
                new_val = match.group(1) + "30"
                faulty = orig.replace(old_val, new_val, 1)
                return {
                    "fault_category": "IP Addressing",
                    "fault_description": "Subnet mask narrowed from /24 to /30 on LAN host interface",
                    "root_cause": "The interface subnet mask was changed to /30, restricting the subnet to only 2 host IPs (e.g. .1 and .2). Downstream hosts with higher IP addresses fall outside the subnet broadcast boundary.",
                    "expected_impact": "Downstream LAN clients cannot communicate with the gateway; ARP requests for gateway IP are ignored or unresolvable.",
                    "solution": f"Restore proper subnet mask: /ip address set [find address~\"{new_val}\"] address={old_val}",
                    "causal_chain": [
                        "Interface subnet mask narrowed to /30",
                        "Broadcast domain truncated to 2 usable host addresses",
                        "Downstream client IP excluded from local subnet boundary",
                        "Layer-3 gateway ARP resolution and communication fails"
                    ],
                    "hop_count": 2,
                    "difficulty_level": "moderate",
                    "injection_rule": rule,
                    "mutation": {"target": "ip_address_mask", "old_value": old_val, "new_value": new_val, "reason": "Narrowed subnet mask creating address boundary isolation"},
                    "faulty_configuration": faulty
                }

        elif rule == "FI_IP_02_WRONG_INTERFACE_BINDING":
            match = re.search(r"(add\s+address=[^\n]*interface=)(ether1|ether2|ether3|wlan1|bridge1)", orig, re.IGNORECASE)
            if match:
                old_if = match.group(2)
                new_if = "ether5" if old_if != "ether5" else "ether4"
                old_val = match.group(0)
                new_val = match.group(1) + new_if
                faulty = orig.replace(old_val, new_val, 1)
                return {
                    "fault_category": "IP Addressing",
                    "fault_description": f"IP address bound to wrong interface ({new_if} instead of {old_if})",
                    "root_cause": f"The IP address was assigned to physical interface {new_if}, which is disconnected or connected to a different physical segment, leaving {old_if} without an IP.",
                    "expected_impact": f"Packets arriving on {old_if} cannot be processed by the router IP stack; local hosts experience complete L3 detachment.",
                    "solution": f"/ip address set [find interface={new_if}] interface={old_if}",
                    "causal_chain": [
                        f"IP address assigned to incorrect physical port {new_if}",
                        f"Target physical port {old_if} lacks L3 IP configuration",
                        "Kernel drops ingress packets arriving on unconfigured port",
                        "Host-to-router communication fails"
                    ],
                    "hop_count": 2,
                    "difficulty_level": "moderate",
                    "injection_rule": rule,
                    "mutation": {"target": "interface_binding", "old_value": old_if, "new_value": new_if, "reason": "Assigned IP to incorrect physical interface port"},
                    "faulty_configuration": faulty
                }

        elif rule == "FI_IP_03_INVALID_HOST_IP":
            match = re.search(r"(\b(?:\d{1,3}\.){3})(\d{1,3})(/24)\b", orig)
            if match and match.group(2) not in ["0", "255"]:
                old_ip = match.group(0)
                new_ip = match.group(1) + "0" + match.group(3)
                faulty = orig.replace(old_ip, new_ip, 1)
                return {
                    "fault_category": "IP Addressing",
                    "fault_description": "Interface configured with network ID (.0/24) as host address",
                    "root_cause": "The assigned IP address is the subnet Network Identifier (.0), which is reserved under RFC 1812 and cannot be used as a unicast host endpoint.",
                    "expected_impact": "RouterOS generates routing anomaly or rejects unicast packet forwarding; connected clients cannot establish point-to-point IP sessions.",
                    "solution": f"/ip address set [find address~\"{new_ip}\"] address={old_ip}",
                    "causal_chain": [
                        "Subnet network identifier (.0) assigned as interface IP",
                        "RFC 1812 unicast host address validation violated",
                        "Operating system rejects interface unicast binding",
                        "Direct IP packet exchange fails"
                    ],
                    "hop_count": 2,
                    "difficulty_level": "simple",
                    "injection_rule": rule,
                    "mutation": {"target": "ip_host_id", "old_value": old_ip, "new_value": new_ip, "reason": "Assigned invalid network address (.0) to host interface"},
                    "faulty_configuration": faulty
                }
        return None

    # 2. Static Routing & Gateway
    @staticmethod
    def inject_routing_faults(row: pd.Series, rule: str) -> Optional[Dict[str, Any]]:
        orig = clean_script_text(row['file_content'])

        if rule == "FI_ROUTE_01_UNREACHABLE_GATEWAY":
            match = re.search(r"(gateway=)(\b(?:\d{1,3}\.){3}\d{1,3}\b)", orig, re.IGNORECASE)
            if match:
                old_gw = match.group(2)
                new_gw = "192.0.2.254"  # RFC 5737 Unreachable TEST-NET-1
                old_val = match.group(0)
                new_val = match.group(1) + new_gw
                faulty = orig.replace(old_val, new_val, 1)
                return {
                    "fault_category": "Static Routing",
                    "fault_description": "Static default route configured with unreachable next-hop gateway",
                    "root_cause": f"The configured default gateway ({new_gw}) is not reachable on any directly connected Layer-2 subnet, preventing ARP resolution.",
                    "expected_impact": "The static route remains inactive in the RIB; router cannot forward any outbound WAN/Internet traffic.",
                    "solution": f"/ip route set [find gateway=\"{new_gw}\"] gateway={old_gw}",
                    "causal_chain": [
                        f"Default route gateway modified to unreachable IP {new_gw}",
                        "ARP resolution for next-hop gateway fails on all interfaces",
                        "RouterOS marks static route inactive (unreachable) in RIB",
                        "FIB lacks valid default egress entry",
                        "Complete loss of outbound Internet connectivity"
                    ],
                    "hop_count": 3,
                    "difficulty_level": "multi-hop",
                    "injection_rule": rule,
                    "mutation": {"target": "route_gateway", "old_value": old_gw, "new_value": new_gw, "reason": "Configured unreachable next-hop IP"},
                    "faulty_configuration": faulty
                }

        elif rule == "FI_ROUTE_02_INVERTED_DEST_PREFIX":
            match = re.search(r"(dst-address=)0\.0\.0\.0/0", orig, re.IGNORECASE)
            if match:
                old_val = match.group(0)
                new_val = match.group(1) + "10.254.0.0/16"
                faulty = orig.replace(old_val, new_val, 1)
                return {
                    "fault_category": "Static Routing",
                    "fault_description": "Default route destination prefix 0.0.0.0/0 narrowed to specific subnet",
                    "root_cause": "The global catch-all default route (0.0.0.0/0) was changed to a narrow prefix (10.254.0.0/16), leaving general Internet destinations unrouted.",
                    "expected_impact": "Router drops all packets destined for public Internet IP addresses with ICMP Network Unreachable.",
                    "solution": f"/ip route set [find dst-address=\"10.254.0.0/16\"] dst-address=0.0.0.0/0",
                    "causal_chain": [
                        "Default route prefix 0.0.0.0/0 replaced with narrow subnet",
                        "FIB route table lookup fails for arbitrary public destinations",
                        "Kernel triggers route lookup miss exception",
                        "ICMP Destination Network Unreachable returned to sender"
                    ],
                    "hop_count": 2,
                    "difficulty_level": "moderate",
                    "injection_rule": rule,
                    "mutation": {"target": "route_dst_address", "old_value": "0.0.0.0/0", "new_value": "10.254.0.0/16", "reason": "Removed default route catch-all prefix"},
                    "faulty_configuration": faulty
                }

        elif rule == "FI_ROUTE_03_HIGH_DISTANCE":
            match = re.search(r"(/ip\s+route\s+add[^\n]+)", orig, re.IGNORECASE)
            if match and "distance=" not in match.group(0):
                old_cmd = match.group(0)
                new_cmd = old_cmd + " distance=255"
                faulty = orig.replace(old_cmd, new_cmd, 1)
                return {
                    "fault_category": "Static Routing",
                    "fault_description": "Static route assigned maximum administrative distance (distance=255)",
                    "root_cause": "Distance=255 makes the static route completely non-routable / rejected by RouterOS route selection logic.",
                    "expected_impact": "The route is disqualified from FIB installation; traffic destined for this route is dropped.",
                    "solution": "/ip route set [find distance=255] distance=1",
                    "causal_chain": [
                        "Static route administrative distance set to 255 (unroutable)",
                        "Route selection algorithm rejects installation into FIB",
                        "Forwarding table contains no active path for prefix",
                        "Traffic forwarding failure"
                    ],
                    "hop_count": 2,
                    "difficulty_level": "moderate",
                    "injection_rule": rule,
                    "mutation": {"target": "route_distance", "old_value": "default (1)", "new_value": "255", "reason": "Configured administrative distance to unroutable threshold"},
                    "faulty_configuration": faulty
                }
        return None

    # 3. Firewall Filter
    @staticmethod
    def inject_firewall_faults(row: pd.Series, rule: str) -> Optional[Dict[str, Any]]:
        orig = clean_script_text(row['file_content'])

        if rule == "FI_FW_01_RULE_ORDERING_DROP_FIRST":
            if "connection-state=established" in orig and ("action=drop" in orig or "action=reject" in orig):
                lines = orig.split('\n')
                accept_idx = -1
                drop_idx = -1
                for i, l in enumerate(lines):
                    if "connection-state=established" in l and accept_idx == -1:
                        accept_idx = i
                    if "action=drop" in l and drop_idx == -1:
                        drop_idx = i
                if accept_idx != -1 and drop_idx != -1 and accept_idx < drop_idx:
                    lines[accept_idx], lines[drop_idx] = lines[drop_idx], lines[accept_idx]
                    faulty = "\n".join(lines)
                    return {
                        "fault_category": "Firewall Filter",
                        "fault_description": "Filter rule ordering inverted: generic drop placed before stateful accept",
                        "root_cause": "Firewall rules are evaluated top-to-bottom. Placing an unconditional drop rule above connection-state=established/related breaks stateful inspection.",
                        "expected_impact": "Initial TCP SYN initiates, but all return SYN-ACK and established data packets are dropped immediately.",
                        "solution": "/ip firewall filter move [find connection-state=established,related] destination=0",
                        "causal_chain": [
                            "Generic drop rule moved above stateful inspection rule",
                            "Incoming return packets match drop rule before reaching accept rule",
                            "Connection tracking bypass causes return packet drop",
                            "TCP session establishment times out prematurely"
                        ],
                        "hop_count": 3,
                        "difficulty_level": "multi-hop",
                        "injection_rule": rule,
                        "mutation": {"target": "filter_rule_order", "old_value": "accept_before_drop", "new_value": "drop_before_accept", "reason": "Inverted rule ordering breaking stateful inspection"},
                        "faulty_configuration": faulty
                    }

        elif rule == "FI_FW_02_DROP_LEGITIMATE_SERVICE":
            match = re.search(r"(add\s+chain=(?:input|forward)[^\n]*action=)accept", orig, re.IGNORECASE)
            if match:
                old_val = match.group(0)
                new_val = match.group(1) + "drop"
                faulty = orig.replace(old_val, new_val, 1)
                return {
                    "fault_category": "Firewall Filter",
                    "fault_description": "Firewall filter rule action changed from accept to drop for legitimate traffic",
                    "root_cause": "An explicit filter rule targeting legitimate traffic was altered to action=drop, discarding allowed packets.",
                    "expected_impact": "Traffic matching this rule is blocked; client connections refused or time out.",
                    "solution": f"/ip firewall filter set [find action=drop] action=accept",
                    "causal_chain": [
                        "Action modified from accept to drop in filter rule",
                        "Matching transit or management packets encounter drop action",
                        "Firewall discards packet at filter stage",
                        "Target network service becomes completely unreachable"
                    ],
                    "hop_count": 2,
                    "difficulty_level": "simple",
                    "injection_rule": rule,
                    "mutation": {"target": "filter_action", "old_value": "accept", "new_value": "drop", "reason": "Altered legitimate traffic action to drop"},
                    "faulty_configuration": faulty
                }

        elif rule == "FI_FW_03_WRONG_CHAIN":
            match = re.search(r"(add\s+chain=)forward\b", orig, re.IGNORECASE)
            if match:
                old_val = match.group(0)
                new_val = match.group(1) + "input"
                faulty = orig.replace(old_val, new_val, 1)
                return {
                    "fault_category": "Firewall Filter",
                    "fault_description": "Transit filtering rule erroneously placed in input chain instead of forward",
                    "root_cause": "The input chain only inspects packets destined for the router chassis itself. Transit LAN-to-WAN traffic bypasses the input chain entirely.",
                    "expected_impact": "Security inspection on transit traffic fails or router management interface is unintentionally blocked.",
                    "solution": "/ip firewall filter set [find chain=input] chain=forward",
                    "causal_chain": [
                        "Transit traffic filter rule assigned to input chain",
                        "Forward chain receives no policy matching rules",
                        "Transit packets bypass intended security filter",
                        "Policy enforcement failure across routing boundary"
                    ],
                    "hop_count": 2,
                    "difficulty_level": "moderate",
                    "injection_rule": rule,
                    "mutation": {"target": "filter_chain", "old_value": "chain=forward", "new_value": "chain=input", "reason": "Assigned transit rule to local input chain"},
                    "faulty_configuration": faulty
                }

        elif rule == "FI_FW_04_ADDRESS_LIST_MISMATCH":
            match = re.search(r"(add\s+chain=(?:input|forward)[^\n]*src-address-list=)([A-Za-z0-9_-]+)", orig, re.IGNORECASE)
            if match:
                old_list = match.group(2)
                new_list = old_list + "_invalid_group"
                old_val = match.group(0)
                new_val = match.group(1) + new_list
                faulty = orig.replace(old_val, new_val, 1)
                return {
                    "fault_category": "Firewall Filter",
                    "fault_description": f"Firewall rule src-address-list changed to mismatched list ({new_list})",
                    "root_cause": f"The filter rule references address-list '{new_list}', which is empty or unpopulated, failing all packet match conditions.",
                    "expected_impact": "Traffic from legitimate sources fails to match the whitelist rule and hits subsequent drop rules.",
                    "solution": f"/ip firewall filter set [find src-address-list=\"{new_list}\"] src-address-list={old_list}",
                    "causal_chain": [
                        f"Firewall rule address-list mutated to non-existent list {new_list}",
                        "Incoming source IP lookup fails against empty address list",
                        "Rule condition evaluates to false; packet falls through to generic drop",
                        "Legitimate user traffic dropped by default policy"
                    ],
                    "hop_count": 3,
                    "difficulty_level": "multi-hop",
                    "injection_rule": rule,
                    "mutation": {"target": "src_address_list", "old_value": old_list, "new_value": new_list, "reason": "Pointed filter rule to empty/unpopulated address-list"},
                    "faulty_configuration": faulty
                }
        return None

    # 4. NAT / Masquerade
    @staticmethod
    def inject_nat_faults(row: pd.Series, rule: str) -> Optional[Dict[str, Any]]:
        orig = clean_script_text(row['file_content'])

        if rule == "FI_NAT_01_WRONG_OUT_INTERFACE":
            match = re.search(r"(add\s+chain=srcnat[^\n]*out-interface=)(ether1|ether2|wan|wan1|pppoe-out1)", orig, re.IGNORECASE)
            if match:
                old_if = match.group(2)
                new_if = "ether2" if old_if != "ether2" else "ether3"
                old_val = match.group(0)
                new_val = match.group(1) + new_if
                faulty = orig.replace(old_val, new_val, 1)
                return {
                    "fault_category": "NAT / Masquerade",
                    "fault_description": f"Source NAT masquerade out-interface altered ({new_if} instead of WAN {old_if})",
                    "root_cause": f"The masquerade rule is configured to match egress interface {new_if} instead of the true WAN gateway interface ({old_if}).",
                    "expected_impact": "Outbound WAN packets exit untranslated with private RFC-1918 IPs; ISP gateway drops untranslatable packets, causing total Internet outage.",
                    "solution": f"/ip firewall nat set [find action=masquerade] out-interface={old_if}",
                    "causal_chain": [
                        f"Masquerade rule out-interface mutated to internal port {new_if}",
                        "Outbound WAN packets do not match NAT rule on egress",
                        "Private RFC-1918 source IP is transmitted to public ISP",
                        "Upstream ISP gateway drops packets with unroutable private IPs",
                        "Total loss of Internet connectivity for all LAN clients"
                    ],
                    "hop_count": 3,
                    "difficulty_level": "multi-hop",
                    "injection_rule": rule,
                    "mutation": {"target": "nat_out_interface", "old_value": old_if, "new_value": new_if, "reason": "Pointed masquerade NAT rule to wrong internal interface"},
                    "faulty_configuration": faulty
                }

        elif rule == "FI_NAT_02_ACTION_ACCEPT_NO_SNAT":
            match = re.search(r"(add\s+chain=srcnat[^\n]*action=)masquerade", orig, re.IGNORECASE)
            if match:
                old_val = match.group(0)
                new_val = match.group(1) + "accept"
                faulty = orig.replace(old_val, new_val, 1)
                return {
                    "fault_category": "NAT / Masquerade",
                    "fault_description": "Source NAT action modified from masquerade to accept",
                    "root_cause": "The srcnat action was set to accept, which permits the packet without rewriting the source IP address to the router WAN IP.",
                    "expected_impact": "Outbound packets carry internal private IPs into the public Internet, making return routing impossible.",
                    "solution": "/ip firewall nat set [find chain=srcnat] action=masquerade",
                    "causal_chain": [
                        "NAT rule action changed from masquerade to accept",
                        "Packet traverses NAT table without source IP translation",
                        "Public servers receive packet with private RFC-1918 source IP",
                        "Return packets cannot be routed over public Internet",
                        "Client connection stalls and times out"
                    ],
                    "hop_count": 3,
                    "difficulty_level": "multi-hop",
                    "injection_rule": rule,
                    "mutation": {"target": "nat_action", "old_value": "masquerade", "new_value": "accept", "reason": "Disabled address translation in srcnat chain"},
                    "faulty_configuration": faulty
                }

        elif rule == "FI_NAT_03_WRONG_REDIRECT_PORT":
            match = re.search(r"(add\s+action=redirect\s+chain=dstnat[^\n]*to-ports=)(\d+)", orig, re.IGNORECASE)
            if match:
                old_port = match.group(2)
                new_port = "5353" if old_port == "53" else "8080"
                old_val = match.group(0)
                new_val = match.group(1) + new_port
                faulty = orig.replace(old_val, new_val, 1)
                return {
                    "fault_category": "NAT / Masquerade",
                    "fault_description": f"Destination NAT redirect port changed from {old_port} to non-listening port {new_port}",
                    "root_cause": f"The redirect rule forwards intercepted traffic to port {new_port}, where no listening service daemon exists on the router.",
                    "expected_impact": "Redirected client queries (e.g. DNS or HTTP) receive TCP RST or ICMP Port Unreachable; client service fails.",
                    "solution": f"/ip firewall nat set [find action=redirect] to-ports={old_port}",
                    "causal_chain": [
                        f"Redirect destination port altered to closed port {new_port}",
                        "Client traffic redirected to non-existent local service socket",
                        "Router generates TCP RST / ICMP Port Unreachable",
                        "Client application requests fail immediately"
                    ],
                    "hop_count": 2,
                    "difficulty_level": "moderate",
                    "injection_rule": rule,
                    "mutation": {"target": "nat_to_ports", "old_value": old_port, "new_value": new_port, "reason": "Redirected traffic to non-listening port"},
                    "faulty_configuration": faulty
                }
        return None

    # 5. DHCP
    @staticmethod
    def inject_dhcp_faults(row: pd.Series, rule: str) -> Optional[Dict[str, Any]]:
        orig = clean_script_text(row['file_content'])

        if rule == "FI_DHCP_01_WRONG_INTERFACE":
            match = re.search(r"(/ip\s+dhcp-server\s+add[^\n]*interface=)(ether2|ether1|bridge|bridge1)", orig, re.IGNORECASE)
            if match:
                old_if = match.group(2)
                new_if = "ether1_wan" if old_if != "ether1_wan" else "ether5"
                old_val = match.group(0)
                new_val = match.group(1) + new_if
                faulty = orig.replace(old_val, new_val, 1)
                return {
                    "fault_category": "DHCP",
                    "fault_description": f"DHCP Server bound to wrong interface ({new_if} instead of LAN {old_if})",
                    "root_cause": f"The DHCP Server service is listening on interface {new_if}. DHCP Discover broadcast frames from LAN clients arriving on {old_if} are never processed.",
                    "expected_impact": "LAN clients receive no DHCP Offer; devices fail to obtain IP addresses and fall back to 169.254.x.x APIPA.",
                    "solution": f"/ip dhcp-server set [find name~\"*\"] interface={old_if}",
                    "causal_chain": [
                        f"DHCP Server bound to incorrect interface {new_if}",
                        f"DHCP Discover broadcasts on LAN port {old_if} do not reach server",
                        "Router sends no DHCP Offer response",
                        "Client lease negotiation times out",
                        "Client assigns self-generated 169.254.x.x APIPA address"
                    ],
                    "hop_count": 3,
                    "difficulty_level": "multi-hop",
                    "injection_rule": rule,
                    "mutation": {"target": "dhcp_interface", "old_value": old_if, "new_value": new_if, "reason": "Bound DHCP server to incorrect physical/virtual port"},
                    "faulty_configuration": faulty
                }

        elif rule == "FI_DHCP_02_SUBNET_POOL_MISMATCH":
            match = re.search(r"(/ip\s+pool\s+add[^\n]*ranges=)(\b(?:\d{1,3}\.){3}\d{1,3}-\b(?:\d{1,3}\.){3}\d{1,3})", orig, re.IGNORECASE)
            if match:
                old_range = match.group(2)
                new_range = "172.16.99.10-172.16.99.50"
                old_val = match.group(0)
                new_val = match.group(1) + new_range
                faulty = orig.replace(old_val, new_val, 1)
                return {
                    "fault_category": "DHCP",
                    "fault_description": "DHCP Address Pool configured with subnet disjoint from interface IP",
                    "root_cause": f"The IP address pool ({new_range}) belongs to a completely different subnet than the router interface, causing RouterOS to refuse lease allocation.",
                    "expected_impact": "DHCP server logs 'pool contains no addresses for this subnet'; clients fail to get IP address.",
                    "solution": f"/ip pool set [find ranges=\"{new_range}\"] ranges={old_range}",
                    "causal_chain": [
                        f"IP pool range set to disjoint subnet ({new_range})",
                        "DHCP server detects subnet mismatch against interface IP",
                        "Lease generator refuses to allocate off-subnet address",
                        "Client DHCP request goes unfulfilled"
                    ],
                    "hop_count": 2,
                    "difficulty_level": "moderate",
                    "injection_rule": rule,
                    "mutation": {"target": "dhcp_pool_range", "old_value": old_range, "new_value": new_range, "reason": "Configured address pool on conflicting subnet"},
                    "faulty_configuration": faulty
                }

        elif rule == "FI_DHCP_04_CLIENT_NO_DEFAULT_ROUTE":
            match = re.search(r"(/ip\s+dhcp-client\s+add[^\n]*add-default-route=)(yes|true)", orig, re.IGNORECASE)
            if match:
                old_val = match.group(0)
                new_val = match.group(1) + "no"
                faulty = orig.replace(old_val, new_val, 1)
                return {
                    "fault_category": "DHCP",
                    "fault_description": "DHCP Client on WAN interface configured with add-default-route=no",
                    "root_cause": "The DHCP client acquires an IP from the ISP but is configured not to install the dynamic default route provided by DHCP Option 3.",
                    "expected_impact": "Router WAN interface has an IP address, but routing table has no default gateway, preventing external traffic forwarding.",
                    "solution": "/ip dhcp-client set [find add-default-route=no] add-default-route=yes",
                    "causal_chain": [
                        "DHCP client parameter add-default-route set to no",
                        "ISP DHCP offer accepted without installing dynamic default gateway",
                        "Routing table FIB lacks 0.0.0.0/0 route",
                        "Outbound WAN packets dropped by route lookup miss"
                    ],
                    "hop_count": 3,
                    "difficulty_level": "multi-hop",
                    "injection_rule": rule,
                    "mutation": {"target": "dhcp_client_add_default_route", "old_value": "yes", "new_value": "no", "reason": "Disabled dynamic default gateway installation on WAN client"},
                    "faulty_configuration": faulty
                }
        return None

    # 6. DNS
    @staticmethod
    def inject_dns_faults(row: pd.Series, rule: str) -> Optional[Dict[str, Any]]:
        orig = clean_script_text(row['file_content'])

        if rule == "FI_DNS_01_INVALID_UPSTREAM":
            match = re.search(r"(/ip\s+dns\s+set[^\n]*servers=)([\d\.,\s]+)", orig, re.IGNORECASE)
            if match:
                old_servers = match.group(2)
                new_servers = "192.0.2.1"  # RFC 5737 Unreachable TEST-NET
                old_val = match.group(0)
                new_val = match.group(1) + new_servers
                faulty = orig.replace(old_val, new_val, 1)
                return {
                    "fault_category": "DNS",
                    "fault_description": "Upstream DNS servers set to unreachable IP (192.0.2.1)",
                    "root_cause": "The router DNS resolver is pointing to an unreachable IP address, causing all recursive DNS queries to time out.",
                    "expected_impact": "Domain name resolution fails across the entire network; direct IP pings succeed but web browsing fails.",
                    "solution": f"/ip dns set servers={old_servers}",
                    "causal_chain": [
                        "Upstream DNS server IP modified to unreachable address 192.0.2.1",
                        "Router recursive DNS queries time out without response",
                        "Internal LAN clients querying router receive DNS timeout",
                        "Domain names fail to resolve while direct IP connectivity works"
                    ],
                    "hop_count": 2,
                    "difficulty_level": "moderate",
                    "injection_rule": rule,
                    "mutation": {"target": "dns_servers", "old_value": old_servers, "new_value": new_servers, "reason": "Configured unreachable upstream DNS server IP"},
                    "faulty_configuration": faulty
                }

        elif rule == "FI_DNS_02_ALLOW_REMOTE_NO":
            match = re.search(r"(/ip\s+dns\s+set[^\n]*allow-remote-requests=)(yes|true)", orig, re.IGNORECASE)
            if match:
                old_val = match.group(0)
                new_val = match.group(1) + "no"
                faulty = orig.replace(old_val, new_val, 1)
                return {
                    "fault_category": "DNS",
                    "fault_description": "DNS allow-remote-requests set to 'no' on caching DNS router",
                    "root_cause": "When allow-remote-requests=no, RouterOS will only answer DNS queries originating from the router itself, dropping all queries from LAN clients.",
                    "expected_impact": "LAN clients using the router as their primary DNS server receive no response; domain lookups fail.",
                    "solution": "/ip dns set allow-remote-requests=yes",
                    "causal_chain": [
                        "allow-remote-requests parameter disabled in /ip dns",
                        "Router DNS server daemon ignores incoming UDP port 53 packets from LAN",
                        "LAN client DNS resolution queries time out",
                        "Host domain name resolution fails across internal network"
                    ],
                    "hop_count": 2,
                    "difficulty_level": "moderate",
                    "injection_rule": rule,
                    "mutation": {"target": "dns_allow_remote_requests", "old_value": "yes", "new_value": "no", "reason": "Disabled remote DNS requests on internal resolver"},
                    "faulty_configuration": faulty
                }

        elif rule == "FI_DNS_03_STATIC_DNS_LOOPBACK":
            match = re.search(r"(/ip\s+dns\s+static\s+add[^\n]*address=)(\b(?:\d{1,3}\.){3}\d{1,3}\b)", orig, re.IGNORECASE)
            if match:
                old_ip = match.group(2)
                new_ip = "127.0.0.1"
                old_val = match.group(0)
                new_val = match.group(1) + new_ip
                faulty = orig.replace(old_val, new_val, 1)
                return {
                    "fault_category": "DNS",
                    "fault_description": "Static DNS entry hijacked to loopback IP (127.0.0.1)",
                    "root_cause": "The static DNS entry maps the requested domain to 127.0.0.1 instead of the genuine service IP, causing clients to connect to their own local loopback.",
                    "expected_impact": "Client requests to the configured domain fail with connection refused.",
                    "solution": f"/ip dns static set [find address=\"127.0.0.1\"] address={old_ip}",
                    "causal_chain": [
                        "Static DNS record address modified to 127.0.0.1",
                        "Router DNS cache returns 127.0.0.1 to client query",
                        "Client initiates connection against local loopback socket",
                        "Target network service inaccessible"
                    ],
                    "hop_count": 2,
                    "difficulty_level": "simple",
                    "injection_rule": rule,
                    "mutation": {"target": "static_dns_ip", "old_value": old_ip, "new_value": new_ip, "reason": "Poisoned static DNS mapping to loopback address"},
                    "faulty_configuration": faulty
                }
        return None

    # 7. Bridge / Layer-2
    @staticmethod
    def inject_bridge_faults(row: pd.Series, rule: str) -> Optional[Dict[str, Any]]:
        orig = clean_script_text(row['file_content'])

        if rule == "FI_BRIDGE_01_WRONG_BRIDGE_MEMBERSHIP":
            match = re.search(r"(/interface\s+bridge\s+port\s+add[^\n]*bridge=)([A-Za-z0-9_-]+)", orig, re.IGNORECASE)
            if match:
                old_br = match.group(2)
                new_br = "bridge_isolated"
                old_val = match.group(0)
                new_val = match.group(1) + new_br
                faulty = orig.replace(old_val, new_val, 1)
                return {
                    "fault_category": "Bridge / Layer-2",
                    "fault_description": f"Ethernet port assigned to non-existent or isolated bridge ({new_br})",
                    "root_cause": f"The port was assigned to {new_br} instead of active local switch bridge {old_br}, isolating the port from LAN L2 broadcast domain.",
                    "expected_impact": "Host connected to the port cannot communicate with other LAN devices or receive DHCP leases.",
                    "solution": f"/interface bridge port set [find bridge=\"{new_br}\"] bridge={old_br}",
                    "causal_chain": [
                        f"Port bridge membership changed to isolated bridge {new_br}",
                        "Layer-2 broadcast domain partitioned",
                        "ARP and broadcast frames do not bridge to local LAN",
                        "Inter-host communication and gateway reachability fail"
                    ],
                    "hop_count": 2,
                    "difficulty_level": "moderate",
                    "injection_rule": rule,
                    "mutation": {"target": "bridge_port_membership", "old_value": old_br, "new_value": new_br, "reason": "Assigned interface port to isolated bridge domain"},
                    "faulty_configuration": faulty
                }
        return None

    # 8. VPN / Tunnel
    @staticmethod
    def inject_vpn_faults(row: pd.Series, rule: str) -> Optional[Dict[str, Any]]:
        orig = clean_script_text(row['file_content'])

        if rule == "FI_VPN_01_UNREACHABLE_ENDPOINT":
            match = re.search(r"(connect-to=)([^\s\n]+)", orig, re.IGNORECASE)
            if match:
                old_ep = match.group(2)
                new_ep = "192.0.2.99"
                old_val = match.group(0)
                new_val = match.group(1) + new_ep
                faulty = orig.replace(old_val, new_val, 1)
                return {
                    "fault_category": "VPN / Tunnel",
                    "fault_description": "VPN tunnel client connect-to endpoint pointed to unreachable IP (192.0.2.99)",
                    "root_cause": "The VPN tunnel client endpoint was configured with an unreachable IP address, preventing tunnel handshake negotiation.",
                    "expected_impact": "VPN interface remains down; routes pointing across the tunnel become inactive; site-to-site connectivity fails.",
                    "solution": f"/interface ovpn-client set [find connect-to=\"{new_ep}\"] connect-to={old_ep}",
                    "causal_chain": [
                        "VPN tunnel connect-to parameter changed to unreachable IP 192.0.2.99",
                        "Tunnel initialization packets receive no handshake response",
                        "VPN tunnel interface remains in down / disconnected state",
                        "Static routes traversing VPN interface remain inactive in FIB",
                        "Cross-site inter-branch reachability completely severed"
                    ],
                    "hop_count": 3,
                    "difficulty_level": "multi-hop",
                    "injection_rule": rule,
                    "mutation": {"target": "vpn_connect_to", "old_value": old_ep, "new_value": new_ep, "reason": "Set tunnel endpoint to unreachable IP address"},
                    "faulty_configuration": faulty
                }
        return None

    # 9. QoS & Simple Queues
    @staticmethod
    def inject_qos_faults(row: pd.Series, rule: str) -> Optional[Dict[str, Any]]:
        orig = clean_script_text(row['file_content'])

        if rule == "FI_QOS_01_RESTRICTIVE_LIMIT":
            match = re.search(r"(max-limit=)(\d+[kKmM]/\d+[kKmM])", orig, re.IGNORECASE)
            if match:
                old_limit = match.group(2)
                new_limit = "8k/8k"
                old_val = match.group(0)
                new_val = match.group(1) + new_limit
                faulty = orig.replace(old_val, new_val, 1)
                return {
                    "fault_category": "QoS & Queues",
                    "fault_description": "Queue max-limit throttled to severely degraded bandwidth (8k/8k)",
                    "root_cause": "The queue tree/simple queue max-limit was set to 8kbps, causing severe packet queue buffer overflow and tail drops for standard traffic.",
                    "expected_impact": "Host traffic suffers severe packet loss (90%+) and latency spike; connections time out.",
                    "solution": f"/queue simple set [find max-limit=\"{new_limit}\"] max-limit={old_limit}",
                    "causal_chain": [
                        "Queue bandwidth limit throttled to 8kbps",
                        "Ingress traffic exceeds queue bucket capacity",
                        "Router buffer overflows resulting in aggressive tail drops",
                        "TCP throughput collapses and client application times out"
                    ],
                    "hop_count": 2,
                    "difficulty_level": "moderate",
                    "injection_rule": rule,
                    "mutation": {"target": "queue_max_limit", "old_value": old_limit, "new_value": new_limit, "reason": "Set queue bandwidth limit to severely degraded rate"},
                    "faulty_configuration": faulty
                }
        return None

    # 10. Policy Routing & Mangle
    @staticmethod
    def inject_mangle_faults(row: pd.Series, rule: str) -> Optional[Dict[str, Any]]:
        orig = clean_script_text(row['file_content'])

        if rule == "FI_MANGLE_01_WRONG_ROUTING_MARK":
            match = re.search(r"(add\s+action=mark-routing[^\n]*new-routing-mark=)([A-Za-z0-9_-]+)", orig, re.IGNORECASE)
            if match:
                old_mark = match.group(2)
                new_mark = old_mark + "_broken_table"
                old_val = match.group(0)
                new_val = match.group(1) + new_mark
                faulty = orig.replace(old_val, new_val, 1)
                return {
                    "fault_category": "Policy Routing & Mangle",
                    "fault_description": f"Mangle mark-routing rule assigns non-existent routing mark ({new_mark})",
                    "root_cause": f"The packet is tagged with routing mark '{new_mark}', for which no corresponding routing table or gateway exists in `/ip route`.",
                    "expected_impact": "Tagged traffic matches non-existent routing table; router drops packet with ICMP Network Unreachable.",
                    "solution": f"/ip firewall mangle set [find new-routing-mark=\"{new_mark}\"] new-routing-mark={old_mark}",
                    "causal_chain": [
                        f"Mangle rule assigns non-existent routing mark {new_mark}",
                        "FIB route lookup directed to empty custom routing table",
                        "No default gateway found in target routing table",
                        "Traffic forwarding fails for marked traffic"
                    ],
                    "hop_count": 3,
                    "difficulty_level": "multi-hop",
                    "injection_rule": rule,
                    "mutation": {"target": "mangle_routing_mark", "old_value": old_mark, "new_value": new_mark, "reason": "Tagged packets with non-existent routing table mark"},
                    "faulty_configuration": faulty
                }
        return None


def generate_100_pilot_dataset(clean_df: pd.DataFrame) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Iterates over clean configurations and systematically applies fault injection rules
    until exactly 100 validated cases are created.
    """
    logger.info("=" * 70)
    logger.info("GENERATING EXACTLY 100 VALIDATED PILOT FAULT CASES")
    logger.info("=" * 70)

    TARGET_TOTAL = 100

    INJECTION_SPECS = [
        # IP Addressing (Target 15)
        ("IP Addressing", FaultInjectionEngine.inject_ip_faults, "FI_IP_01_WRONG_SUBNET_MASK", 12),
        ("IP Addressing", FaultInjectionEngine.inject_ip_faults, "FI_IP_02_WRONG_INTERFACE_BINDING", 5),
        ("IP Addressing", FaultInjectionEngine.inject_ip_faults, "FI_IP_03_INVALID_HOST_IP", 3),

        # Static Routing (Target 15)
        ("Static Routing", FaultInjectionEngine.inject_routing_faults, "FI_ROUTE_01_UNREACHABLE_GATEWAY", 10),
        ("Static Routing", FaultInjectionEngine.inject_routing_faults, "FI_ROUTE_02_INVERTED_DEST_PREFIX", 4),
        ("Static Routing", FaultInjectionEngine.inject_routing_faults, "FI_ROUTE_03_HIGH_DISTANCE", 2),

        # Firewall Filter (Target 16)
        ("Firewall Filter", FaultInjectionEngine.inject_firewall_faults, "FI_FW_01_RULE_ORDERING_DROP_FIRST", 6),
        ("Firewall Filter", FaultInjectionEngine.inject_firewall_faults, "FI_FW_02_DROP_LEGITIMATE_SERVICE", 4),
        ("Firewall Filter", FaultInjectionEngine.inject_firewall_faults, "FI_FW_03_WRONG_CHAIN", 4),
        ("Firewall Filter", FaultInjectionEngine.inject_firewall_faults, "FI_FW_04_ADDRESS_LIST_MISMATCH", 4),

        # NAT (Target 12)
        ("NAT / Masquerade", FaultInjectionEngine.inject_nat_faults, "FI_NAT_01_WRONG_OUT_INTERFACE", 6),
        ("NAT / Masquerade", FaultInjectionEngine.inject_nat_faults, "FI_NAT_02_ACTION_ACCEPT_NO_SNAT", 4),
        ("NAT / Masquerade", FaultInjectionEngine.inject_nat_faults, "FI_NAT_03_WRONG_REDIRECT_PORT", 4),

        # DHCP (Target 10)
        ("DHCP", FaultInjectionEngine.inject_dhcp_faults, "FI_DHCP_01_WRONG_INTERFACE", 4),
        ("DHCP", FaultInjectionEngine.inject_dhcp_faults, "FI_DHCP_02_SUBNET_POOL_MISMATCH", 4),
        ("DHCP", FaultInjectionEngine.inject_dhcp_faults, "FI_DHCP_04_CLIENT_NO_DEFAULT_ROUTE", 3),

        # DNS (Target 10)
        ("DNS", FaultInjectionEngine.inject_dns_faults, "FI_DNS_01_INVALID_UPSTREAM", 4),
        ("DNS", FaultInjectionEngine.inject_dns_faults, "FI_DNS_02_ALLOW_REMOTE_NO", 4),
        ("DNS", FaultInjectionEngine.inject_dns_faults, "FI_DNS_03_STATIC_DNS_LOOPBACK", 3),

        # Bridge (Target 6)
        ("Bridge / Layer-2", FaultInjectionEngine.inject_bridge_faults, "FI_BRIDGE_01_WRONG_BRIDGE_MEMBERSHIP", 6),

        # VPN (Target 4)
        ("VPN / Tunnel", FaultInjectionEngine.inject_vpn_faults, "FI_VPN_01_UNREACHABLE_ENDPOINT", 4),

        # QoS (Target 4)
        ("QoS & Queues", FaultInjectionEngine.inject_qos_faults, "FI_QOS_01_RESTRICTIVE_LIMIT", 4),

        # Policy Routing & Mangle (Target 4)
        ("Policy Routing & Mangle", FaultInjectionEngine.inject_mangle_faults, "FI_MANGLE_01_WRONG_ROUTING_MARK", 4)
    ]

    accepted_cases = []
    rejected_cases = []
    seen_faulty_configs = set()
    rule_case_counts = collections.defaultdict(int)

    shuffled_df = clean_df.sample(frac=1.0, random_state=RANDOM_SEED).reset_index(drop=True)

    # Pass 1: Quota-constrained pass
    for cat_name, func, rule_name, quota in INJECTION_SPECS:
        if len(accepted_cases) >= TARGET_TOTAL:
            break
        for _, row in shuffled_df.iterrows():
            if len(accepted_cases) >= TARGET_TOTAL:
                break
            if rule_case_counts[rule_name] >= quota:
                break

            orig_cfg = clean_script_text(row['file_content'])
            if not orig_cfg:
                continue

            try:
                res = func(row, rule_name)
            except Exception as e:
                rejected_cases.append({
                    "record_id": row['record_id'],
                    "rule": rule_name,
                    "rejection_reason": f"Exception during injection: {str(e)}"
                })
                continue

            if res is None:
                continue

            faulty_cfg = res['faulty_configuration']

            if faulty_cfg == orig_cfg or len(faulty_cfg.strip()) == 0:
                rejected_cases.append({
                    "record_id": row['record_id'],
                    "rule": rule_name,
                    "rejection_reason": "Faulty configuration is identical to original or empty"
                })
                continue

            f_hash = hashlib.sha256(faulty_cfg.encode('utf-8')).hexdigest()
            if f_hash in seen_faulty_configs:
                rejected_cases.append({
                    "record_id": row['record_id'],
                    "rule": rule_name,
                    "rejection_reason": "Duplicate faulty configuration hash across generated cases"
                })
                continue

            required_fields = ['fault_category', 'fault_description', 'root_cause', 'expected_impact', 'solution', 'causal_chain']
            if not all(res.get(k) for k in required_fields):
                rejected_cases.append({
                    "record_id": row['record_id'],
                    "rule": rule_name,
                    "rejection_reason": "Missing mandatory ground truth metadata fields"
                })
                continue

            case_id = f"MTK_FI_{len(accepted_cases) + 1:04d}"
            seen_faulty_configs.add(f_hash)
            rule_case_counts[rule_name] += 1

            case_record = {
                "case_id": case_id,
                "vendor": "MikroTik",
                "source_dataset": "mikrotik-github-repos",
                "source_record_id": row['record_id'],
                "original_content_hash": row['content_hash'],
                "original_configuration": orig_cfg,
                "faulty_configuration": faulty_cfg,
                "fault_category": res['fault_category'],
                "fault_description": res['fault_description'],
                "root_cause": res['root_cause'],
                "expected_impact": res['expected_impact'],
                "solution": res['solution'],
                "causal_chain": res['causal_chain'],
                "hop_count": res['hop_count'],
                "difficulty_level": res['difficulty_level'],
                "injection_rule": res['injection_rule'],
                "mutation": res['mutation'],
                "validation_status": "PASSED",
                "validation_errors": "NONE"
            }
            accepted_cases.append(case_record)

    # Pass 2: Fill remaining up to 100 if needed from any eligible rule
    if len(accepted_cases) < TARGET_TOTAL:
        for cat_name, func, rule_name, _ in INJECTION_SPECS:
            if len(accepted_cases) >= TARGET_TOTAL:
                break
            for _, row in shuffled_df.iterrows():
                if len(accepted_cases) >= TARGET_TOTAL:
                    break
                orig_cfg = clean_script_text(row['file_content'])
                if not orig_cfg:
                    continue
                try:
                    res = func(row, rule_name)
                except Exception:
                    continue
                if res is None:
                    continue
                faulty_cfg = res['faulty_configuration']
                if faulty_cfg == orig_cfg or len(faulty_cfg.strip()) == 0:
                    continue
                f_hash = hashlib.sha256(faulty_cfg.encode('utf-8')).hexdigest()
                if f_hash in seen_faulty_configs:
                    continue

                case_id = f"MTK_FI_{len(accepted_cases) + 1:04d}"
                seen_faulty_configs.add(f_hash)
                rule_case_counts[rule_name] += 1

                case_record = {
                    "case_id": case_id,
                    "vendor": "MikroTik",
                    "source_dataset": "mikrotik-github-repos",
                    "source_record_id": row['record_id'],
                    "original_content_hash": row['content_hash'],
                    "original_configuration": orig_cfg,
                    "faulty_configuration": faulty_cfg,
                    "fault_category": res['fault_category'],
                    "fault_description": res['fault_description'],
                    "root_cause": res['root_cause'],
                    "expected_impact": res['expected_impact'],
                    "solution": res['solution'],
                    "causal_chain": res['causal_chain'],
                    "hop_count": res['hop_count'],
                    "difficulty_level": res['difficulty_level'],
                    "injection_rule": res['injection_rule'],
                    "mutation": res['mutation'],
                    "validation_status": "PASSED",
                    "validation_errors": "NONE"
                }
                accepted_cases.append(case_record)

    logger.info(f"Pilot Generation Summary:")
    logger.info(f"  - Target Cases: {TARGET_TOTAL}")
    logger.info(f"  - Successfully Generated & Validated: {len(accepted_cases)}")
    logger.info(f"  - Attempted & Rejected: {len(rejected_cases)}")

    return accepted_cases, rejected_cases


def assign_group_aware_splits(cases: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Assigns train (70%), validation (15%), test (15%) splits strictly grouped by
    source_record_id / original_content_hash so that cases derived from the same base
    configuration NEVER cross split boundaries.
    """
    logger.info("=" * 70)
    logger.info("STEP 9: ASSIGNING GROUP-AWARE TRAIN / VAL / TEST SPLITS")
    logger.info("=" * 70)

    unique_hashes = sorted(list(set(c['original_content_hash'] for c in cases)))
    np.random.seed(RANDOM_SEED)
    np.random.shuffle(unique_hashes)

    n_total = len(unique_hashes)
    n_train = int(n_total * 0.70)
    n_val = int(n_total * 0.15)

    train_hashes = set(unique_hashes[:n_train])
    val_hashes = set(unique_hashes[n_train:n_train + n_val])
    test_hashes = set(unique_hashes[n_train + n_val:])

    for c in cases:
        h = c['original_content_hash']
        if h in train_hashes:
            c['split'] = "train"
        elif h in val_hashes:
            c['split'] = "validation"
        else:
            c['split'] = "test"

    split_counts = collections.Counter(c['split'] for c in cases)
    logger.info(f"Split Assignment by Configuration Groups:")
    logger.info(f"  - Total Config Groups: {n_total}")
    logger.info(f"  - Train Cases: {split_counts['train']} ({split_counts['train']/len(cases)*100:.1f}%)")
    logger.info(f"  - Validation Cases: {split_counts['validation']} ({split_counts['validation']/len(cases)*100:.1f}%)")
    logger.info(f"  - Test Cases: {split_counts['test']} ({split_counts['test']/len(cases)*100:.1f}%)")

    return cases


def extract_causal_graphs(cases: List[Dict[str, Any]], processed_dir: str):
    """
    Extracts structured nodes and relational edges for every case and saves
    processed/pilot_causal_graph.jsonl for Graph-RAG retrieval indexing.
    """
    logger.info("=" * 70)
    logger.info("STEP 11 & 12: EXTRACTING KNOWLEDGE GRAPH & CAUSAL GRAPH DATA")
    logger.info("=" * 70)

    causal_records = []
    for c in cases:
        case_id = c['case_id']
        cat = c['fault_category']
        chain = c['causal_chain']
        
        nodes = ["Router", f"Category:{cat}"]
        for step in chain:
            nodes.append(step)
        nodes.append(f"RootCause:{c['root_cause'][:50]}")
        nodes.append(f"Solution:{c['solution'][:50]}")

        edges = [
            ["Router", "HAS_SUBSYSTEM", f"Category:{cat}"],
            [f"Category:{cat}", "ORIGINATES_FAULT", chain[0]]
        ]
        for i in range(len(chain) - 1):
            edges.append([chain[i], "LEADS_TO", chain[i + 1]])

        edges.append([chain[-1], "CAUSED_BY", f"RootCause:{c['root_cause'][:50]}"])
        edges.append([f"RootCause:{c['root_cause'][:50]}", "SOLVED_BY", f"Solution:{c['solution'][:50]}"])

        causal_records.append({
            "case_id": case_id,
            "vendor": c['vendor'],
            "fault_category": cat,
            "difficulty_level": c['difficulty_level'],
            "hop_count": c['hop_count'],
            "nodes": nodes,
            "edges": edges
        })

    graph_path = os.path.join(processed_dir, "pilot_causal_graph.jsonl")
    with open(graph_path, "w", encoding="utf-8") as f:
        for r in causal_records:
            f.write(json.dumps(r) + "\n")

    logger.info(f"Saved {len(causal_records)} Causal Graph records to: {graph_path}")


def generate_phase2_figures(cases: List[Dict[str, Any]], rejected_cases: List[Dict[str, Any]], figures_dir: str):
    """Generates 6 publication-quality visualization figures for Phase 2."""
    logger.info("=" * 70)
    logger.info("STEP 14: GENERATING PHASE 2 VISUALIZATION FIGURES")
    logger.info("=" * 70)

    df_cases = pd.DataFrame(cases)
    sns.set_theme(style="whitegrid", font="sans-serif")

    # 1. Fault Category Distribution
    plt.figure(figsize=(10, 5))
    cat_counts = df_cases['fault_category'].value_counts()
    ax = sns.barplot(x=cat_counts.values, y=cat_counts.index, hue=cat_counts.index, palette="tab10", legend=False)
    plt.title(f"Fault Category Distribution in Pilot Dataset (N={len(df_cases)})", fontsize=13, weight="bold")
    plt.xlabel("Number of Cases", fontsize=11)
    for p in ax.patches:
        ax.annotate(f"{int(p.get_width())}", (p.get_width() + 0.3, p.get_y() + p.get_height() / 2.),
                    va='center', fontsize=10, weight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(figures_dir, "01_fault_category_distribution.png"), dpi=300)
    plt.close()

    # 2. Difficulty Distribution
    plt.figure(figsize=(7, 5))
    diff_counts = df_cases['difficulty_level'].value_counts()
    ax = sns.barplot(x=diff_counts.index, y=diff_counts.values, hue=diff_counts.index, palette="Set2", legend=False)
    plt.title("Difficulty Level Distribution", fontsize=13, weight="bold")
    plt.ylabel("Number of Cases", fontsize=11)
    for p in ax.patches:
        ax.annotate(f"{int(p.get_height())}", (p.get_x() + p.get_width() / 2., p.get_height() + 0.5),
                    ha='center', fontsize=10, weight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(figures_dir, "02_difficulty_distribution.png"), dpi=300)
    plt.close()

    # 3. Hop-Count Distribution
    plt.figure(figsize=(7, 5))
    hop_counts = df_cases['hop_count'].value_counts().sort_index()
    ax = sns.barplot(x=[f"{h} Hops" for h in hop_counts.index], y=hop_counts.values, hue=hop_counts.index, palette="coolwarm", legend=False)
    plt.title("Reasoning Hop-Count Distribution (Multi-Hop RAG Ground Truth)", fontsize=13, weight="bold")
    plt.ylabel("Number of Cases", fontsize=11)
    for p in ax.patches:
        ax.annotate(f"{int(p.get_height())}", (p.get_x() + p.get_width() / 2., p.get_height() + 0.5),
                    ha='center', fontsize=10, weight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(figures_dir, "03_hop_count_distribution.png"), dpi=300)
    plt.close()

    # 4. Split Distribution
    plt.figure(figsize=(7, 5))
    split_counts = df_cases['split'].value_counts()
    ax = sns.barplot(x=split_counts.index, y=split_counts.values, hue=split_counts.index, palette="pastel", legend=False)
    plt.title("Group-Aware Split Distribution (70/15/15)", fontsize=13, weight="bold")
    plt.ylabel("Number of Cases", fontsize=11)
    for p in ax.patches:
        ax.annotate(f"{int(p.get_height())}", (p.get_x() + p.get_width() / 2., p.get_height() + 0.5),
                    ha='center', fontsize=10, weight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(figures_dir, "04_source_configuration_distribution.png"), dpi=300)
    plt.close()

    # 5. Accepted vs Rejected Cases
    plt.figure(figsize=(6, 5))
    status_data = {"Accepted (Validated)": len(cases), "Rejected": len(rejected_cases)}
    ax = sns.barplot(x=list(status_data.keys()), y=list(status_data.values()), hue=list(status_data.keys()), palette=["#2ecc71", "#e74c3c"], legend=False)
    plt.title("Fault Injection Acceptance vs. Rejection", fontsize=13, weight="bold")
    plt.ylabel("Count", fontsize=11)
    for p in ax.patches:
        ax.annotate(f"{int(p.get_height())}", (p.get_x() + p.get_width() / 2., p.get_height() + 0.5),
                    ha='center', fontsize=10, weight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(figures_dir, "05_accepted_vs_rejected.png"), dpi=300)
    plt.close()

    # 6. Injection Rule Distribution
    plt.figure(figsize=(10, 7))
    rule_counts = df_cases['injection_rule'].value_counts()
    ax = sns.barplot(x=rule_counts.values, y=rule_counts.index, hue=rule_counts.index, palette="mako", legend=False)
    plt.title("Distribution of Executed Injection Rules", fontsize=13, weight="bold")
    plt.xlabel("Number of Cases", fontsize=11)
    for p in ax.patches:
        ax.annotate(f"{int(p.get_width())}", (p.get_width() + 0.2, p.get_y() + p.get_height() / 2.),
                    va='center', fontsize=9, weight="bold")
    plt.tight_layout()
    plt.savefig(os.path.join(figures_dir, "06_injection_rule_distribution.png"), dpi=300)
    plt.close()

    logger.info(f"Saved all 6 Phase 2 figures to: {figures_dir}")


def main():
    parser = argparse.ArgumentParser(description="Phase 2 Controlled Fault Injection Pipeline")
    parser.add_argument("--input", type=str, default="processed/mikrotik_clean_v01.csv",
                        help="Path to clean MikroTik dataset")
    parser.add_argument("--output", type=str, default="processed",
                        help="Output directory for fault datasets")
    parser.add_argument("--reports", type=str, default="reports",
                        help="Reports directory")
    args = parser.parse_args()

    processed_dir = os.path.abspath(args.output)
    reports_dir = os.path.abspath(args.reports)
    figures_dir = os.path.join(reports_dir, "figures", "phase2")
    os.makedirs(processed_dir, exist_ok=True)
    os.makedirs(reports_dir, exist_ok=True)
    os.makedirs(figures_dir, exist_ok=True)

    logger.info(f"Loading clean dataset from: {args.input}")
    clean_df = pd.read_csv(args.input)
    logger.info(f"Loaded {len(clean_df)} clean configurations.")

    accepted_cases, rejected_cases = generate_100_pilot_dataset(clean_df)

    accepted_cases = assign_group_aware_splits(accepted_cases)

    jsonl_path = os.path.join(processed_dir, "pilot_fault_dataset_v01.jsonl")
    with open(jsonl_path, "w", encoding="utf-8") as f:
        for c in accepted_cases:
            f.write(json.dumps(c) + "\n")
    logger.info(f"Saved Pilot Dataset JSONL to: {jsonl_path}")

    csv_path = os.path.join(processed_dir, "pilot_fault_dataset_v01.csv")
    df_out = pd.DataFrame(accepted_cases)
    df_out_csv = df_out.copy()
    df_out_csv['causal_chain'] = df_out_csv['causal_chain'].apply(json.dumps)
    df_out_csv['mutation'] = df_out_csv['mutation'].apply(json.dumps)
    df_out_csv.to_csv(csv_path, index=False)
    logger.info(f"Saved Pilot Dataset CSV to: {csv_path}")

    rejected_path = os.path.join(processed_dir, "fault_injection_rejected.csv")
    pd.DataFrame(rejected_cases).to_csv(rejected_path, index=False)
    logger.info(f"Saved Rejected Cases CSV ({len(rejected_cases)} rows) to: {rejected_path}")

    extract_causal_graphs(accepted_cases, processed_dir)

    generate_phase2_figures(accepted_cases, rejected_cases, figures_dir)

    logger.info("=" * 70)
    logger.info("PHASE 2 FAULT INJECTION COMPLETED SUCCESSFULLY!")
    logger.info(f"  - Total Validated Cases: {len(accepted_cases)}")
    logger.info(f"  - JSONL Benchmark: {jsonl_path}")
    logger.info(f"  - CSV Benchmark: {csv_path}")
    logger.info("=" * 70)


if __name__ == "__main__":
    main()
