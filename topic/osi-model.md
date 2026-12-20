# OSI Model Tag Taxonomy

Tag taxonomy for the OSI model, following the `topic::domain::subdomain`
convention from `ANKI_SYSTEM.md`.

**Root:** `topic::osi` — all OSI model knowledge lives under this single root.
Search with `tag:topic::osi*` to find every card in the ecosystem.

**Scope:** The fundamentals of the OSI reference model: what the model is and why networks are layered, encapsulation
and PDUs, each of the seven layers (its job, its addresses, its main protocols and devices), the TCP/IP model and how
it maps onto OSI, and the model in practice: the L2/L3/L4/L7 vocabulary, addresses by layer, collision and broadcast
domains, devices that span layers, protocols that fit no single layer, and troubleshooting layer by layer. Protocols
appear at the depth needed to place them in a layer; subnet arithmetic, routing protocols, Wi-Fi standards, and each
protocol's own detail are out of scope. Products described in layer terms (AWS ALB and NLB, Istio's ztunnel and
waypoint, Consul's L4 and L7 rules) keep those facts in their own files.

**Version:** The OSI Basic Reference Model as ISO/IEC 7498-1:1994, identical to ITU-T X.200 (07/94), which ITU-T lists
as in force (ISO last confirmed its edition in 2000); the TCP/IP model as the four layers of RFC 1122; port ranges as
RFC 6335. Checked 2026-12-21 against `itu.int` and `iso.org`; RFC 1122 and RFC 6335 were not rechecked.

**Depth rule:** don't go deeper than three levels unless a subtree has 10+ cards.
Every area stays at `topic::osi::<area>::<leaf>`; each of the seven layers is an area of its own (`physical`,
`data-link`, `network`, `transport`, `session`, `presentation`, `application`).

**Related files:**

- `linux.md` — `topic::linux::net::*` and the network tool subtrees (`ping::*`, `traceroute::*`, `ss::*`, `nc::*`,
  `tcpdump::*`) own configuring and inspecting a Linux host's network, including the VLAN and bridge commands, and
  `proxy::concepts::l4-vs-l7` owns the L4 vs L7 proxy; its `net::tcp-ip-model` and `net::devices` predate this file,
  which owns the layer model, the TCP/IP model, and devices by layer for new cards
- `http.md` — `topic::http::*` owns HTTP, TLS, and QUIC themselves, and `fundamentals::layer` the layer HTTP sits at;
  this file keeps the layer model and where protocols fall in it in general (`application::protocols`,
  `practice::ambiguous-protocols`)
- `security.md` — `topic::security::*` owns network security: firewall types (`netsec::firewall-types`), VLAN
  segmentation and hopping (`netsec::vlan`), switch port security, ARP poisoning and spoofing (`net-attack::*`), and
  secure protocol choices; this file keeps the layer mechanisms they act on (`data-link::arp`, `data-link::vlan`,
  `practice::multilayer-devices`)

---

## Table of Contents

- [Model Basics](#model-basics)
- [Encapsulation and PDUs](#encapsulation-and-pdus)
- [Physical Layer](#physical-layer)
- [Data Link Layer](#data-link-layer)
- [Network Layer](#network-layer)
- [Transport Layer](#transport-layer)
- [Session Layer](#session-layer)
- [Presentation Layer](#presentation-layer)
- [Application Layer](#application-layer)
- [TCP/IP Model](#tcpip-model)
- [Layers in Practice](#layers-in-practice)
- [Bloom's Guidance](#blooms-guidance)

---

## Model Basics

```
topic::osi::model::purpose        # OSI Basic Reference Model (ISO/IEC 7498-1, ITU-T X.200): a vendor-neutral framework that splits network communication into seven layers — a reference for design, teaching, and troubleshooting, not an implemented stack
topic::osi::model::layer-order    # the seven layers by number: 1 Physical, 2 Data Link, 3 Network, 4 Transport, 5 Session, 6 Presentation, 7 Application; mnemonics "Please Do Not Throw Sausage Pizza Away" (1→7), "All People Seem To Need Data Processing" (7→1)
topic::osi::model::services       # vertical: layer N gives services to layer N+1 and uses those of layer N−1 through service access points (SAPs); service vs interface vs protocol
topic::osi::model::peer-protocols # horizontal: layer N on one host talks to layer N on the other through that layer's protocol (virtual communication); only layer 1 moves data physically
topic::osi::model::layer-groups   # media layers 1–3 (on every node of the path, hop by hop) vs host layers 4–7 (only on the end hosts, end to end); upper layers 5–7 serve the application, lower layers 1–4 move the data
topic::osi::model::why-layers     # why layer: modularity, vendor interoperability through standard interfaces, change one layer without the others (Ethernet → Wi-Fi under the same IP), divided troubleshooting; costs: header overhead, layer violations in practice
```

---

## Encapsulation and PDUs

```
topic::osi::encap::encapsulation # sending: each layer wraps the data from the layer above in its own header (layer 2 adds a trailer too, the FCS) and hands it down; the bits on the wire carry every layer's header
topic::osi::encap::decapsulation # receiving: each layer checks and strips its header and picks the next layer up from a field in it — EtherType (0x0800 IPv4, 0x86DD IPv6, 0x0806 ARP), IP protocol number (1 ICMP, 6 TCP, 17 UDP), destination port
topic::osi::encap::pdu-names     # PDU name per layer: bits (L1), frame (L2), packet (L3), segment for TCP or datagram for UDP (L4), data (L5–L7)
topic::osi::encap::pdu-sdu       # SDU (service data unit: what the layer above hands down) + PCI (this layer's header) = PDU; one layer's PDU is the SDU of the layer below
topic::osi::encap::overhead      # header overhead: Ethernet 14 bytes + 4-byte FCS, IPv4 20–60, IPv6 40, TCP 20–60, UDP 8; a 1500-byte Ethernet MTU leaves a 1460-byte TCP MSS over IPv4
topic::osi::encap::hop-by-hop    # at each router the frame is stripped and rebuilt (new source and destination MACs) and the TTL drops by one; IP addresses and ports stay the same end to end (NAT aside); a switch forwards the frame unchanged
```

---

## Physical Layer

```
topic::osi::physical::role         # layer 1 moves raw bits over a medium: line coding and signaling (voltage, light, radio), bit timing and synchronization, data rate, connectors and pinouts; no addresses, no frames
topic::osi::physical::media        # media: copper twisted pair (Cat5e, Cat6, RJ45; 100 m per Ethernet run), coaxial, fiber (single-mode for distance, multimode for short runs), radio; attenuation, EMI, crosstalk
topic::osi::physical::transmission # simplex, half duplex, full duplex; bandwidth (the link's bit rate) vs throughput (what is achieved); duplex mismatch: collisions, CRC errors, slow transfers
topic::osi::physical::devices      # layer 1 devices: hub (repeats bits out of every port, one shared collision domain), repeater, media converter, transceivers (SFP), cables; the PHY of a NIC
```

---

## Data Link Layer

```
topic::osi::data-link::role         # layer 2 delivers frames between nodes on the same link or LAN: framing, physical (MAC) addressing, error detection with the FCS, media access control; Ethernet drops a bad frame and leaves recovery to the layers above
topic::osi::data-link::sublayers    # IEEE 802 splits layer 2 into LLC (802.2: multiplexes network-layer protocols) and MAC (addressing, media access, framing); Ethernet II frames skip LLC and name the protocol in the EtherType
topic::osi::data-link::mac-address  # MAC address: 48 bits, written aa:bb:cc:dd:ee:ff; OUI (first 24 bits) names the vendor; broadcast ff:ff:ff:ff:ff:ff; multicast and locally administered bits; meaningful only on the local link
topic::osi::data-link::frame        # Ethernet II frame: destination MAC, source MAC, optional 802.1Q tag, EtherType, payload 46–1500 bytes, FCS (CRC-32); the preamble and SFD belong to layer 1
topic::osi::data-link::media-access # media access control: CSMA/CD for half-duplex Ethernet (unused on full-duplex switched links), CSMA/CA for Wi-Fi (802.11), where a station can't detect collisions
topic::osi::data-link::switching    # switch (multiport bridge): learns source MACs into its MAC address table, forwards by destination MAC, floods unknown unicast and broadcast; STP (802.1D) blocks redundant links to stop loops
topic::osi::data-link::arp          # ARP: resolves an IPv4 address to a MAC on the local link — broadcast request, unicast reply, ARP cache; carried directly in frames (EtherType 0x0806); IPv6 uses NDP over ICMPv6 instead
topic::osi::data-link::vlan         # VLAN (802.1Q): logical LANs on shared switches, one broadcast domain each; 4-byte tag with a 12-bit VLAN ID; access ports (untagged, one VLAN) vs trunk ports (tagged, many VLANs); native VLAN
```

---

## Network Layer

```
topic::osi::network::role            # layer 3 delivers packets between hosts across networks: logical addressing, routing (path choice), forwarding, fragmentation; IP is connectionless and best effort
topic::osi::network::addressing      # logical addresses: IPv4 (32 bits, dotted decimal) and IPv6 (128 bits, hex); hierarchical — network prefix + host part (/24 = 255.255.255.0) — so routers keep one route per network, not per host
topic::osi::network::local-vs-remote # the sender's decision: destination inside my prefix → ARP for the host's MAC and deliver directly; outside it → ARP for the default gateway's MAC and send the frame there
topic::osi::network::routing         # router: forwards by destination IP using its routing table — longest prefix match, default route (0.0.0.0/0); tables filled by static routes or routing protocols (OSPF, BGP); a router splits broadcast domains
topic::osi::network::ttl             # TTL (IPv4) / hop limit (IPv6): decremented at each router; at 0 the packet is dropped and ICMP time exceeded goes back — stops routing loops, and traceroute is built on it
topic::osi::network::icmp            # ICMP (IP protocol 1; ICMPv6 is 58): layer 3 control and error messages carried inside IP — echo request and reply (ping), destination unreachable, time exceeded, fragmentation needed / packet too big
topic::osi::network::fragmentation   # MTU and fragmentation: a packet bigger than a link's MTU is split — by routers in IPv4 unless DF is set, only by the source in IPv6 (minimum MTU 1280); Path MTU Discovery relies on ICMP
```

---

## Transport Layer

```
topic::osi::transport::role         # layer 4 delivers data between processes on two hosts, end to end: segmentation and reassembly, multiplexing by port, and in TCP reliability, ordering, flow and congestion control
topic::osi::transport::ports        # 16-bit ports: well-known 0–1023 (22 SSH, 53 DNS, 80 HTTP, 443 HTTPS), registered 1024–49151, dynamic 49152–65535 (Linux ephemeral default 32768–60999); a connection is a 5-tuple (protocol, source and destination IP and port)
topic::osi::transport::tcp          # TCP: connection-oriented, reliable, ordered byte stream — three-way handshake (SYN, SYN-ACK, ACK), sequence and acknowledgment numbers, retransmission, FIN or RST to close
topic::osi::transport::udp          # UDP: connectionless datagrams, 8-byte header (ports, length, checksum), no delivery, order, or duplicate guarantees; carries DNS, DHCP, NTP, VoIP, streaming, and QUIC
topic::osi::transport::flow-control # TCP flow control (receive window, sliding window: don't overrun the receiver) vs congestion control (congestion window, slow start: don't overrun the network)
topic::osi::transport::tcp-vs-udp   # choosing TCP or UDP: reliability and ordering vs latency, overhead, and multicast; TCP head-of-line blocking; apps on UDP add only the guarantees they need (QUIC rebuilds reliability in user space)
```

---

## Session Layer

```
topic::osi::session::role        # layer 5 manages dialogs between applications: opens, keeps, and closes sessions, controls whose turn it is (half or full duplex), sets synchronization points to resume after a failure
topic::osi::session::in-practice # TCP/IP has no session layer: applications and TCP connections do its job; examples usually cited are the NetBIOS session service, RPC, SOCKS, and PPTP
```

---

## Presentation Layer

```
topic::osi::presentation::role        # layer 6 makes data mutually understandable: translation between representations (character sets ASCII, UTF-8, EBCDIC; byte order), serialization (ASN.1 with BER/DER), compression, encryption
topic::osi::presentation::in-practice # TCP/IP leaves these jobs to the application: JSON, XML, and Protobuf serialization, MIME types, gzip, image formats (JPEG, PNG); TLS encryption is often placed here, though it runs over layer 4
```

---

## Application Layer

```
topic::osi::application::role      # layer 7 is the protocols applications use to reach the network, not the applications themselves: HTTP is layer 7, the browser is not
topic::osi::application::protocols # common layer 7 protocols with their transport and port: HTTP 80 and HTTPS 443 (TCP, or UDP for HTTP/3), DNS 53 (UDP and TCP), DHCP 67/68 (UDP), SSH 22, SMTP 25/587, IMAP 143/993, FTP 20/21, SNMP 161 (UDP), NTP 123 (UDP), LDAP 389
```

---

## TCP/IP Model

```
topic::osi::tcpip::layers  # TCP/IP (Internet) model: four layers in RFC 1122 — Link, Internet, Transport, Application; the five-layer textbook model splits Link into Physical and Data Link
topic::osi::tcpip::mapping # mapping to OSI: Application ↔ OSI 5–7, Transport ↔ 4, Internet ↔ 3, Link ↔ 1–2; protocols at each (HTTP and DNS, TCP and UDP, IP and ICMP, Ethernet and Wi-Fi)
topic::osi::tcpip::vs-osi  # OSI: designed by ISO before its protocols, prescriptive, separates service, interface, and protocol; TCP/IP: described after its protocols (IETF), pragmatic, and won in practice — OSI survives as vocabulary (IS-IS is an OSI-born protocol still in use)
```

---

## Layers in Practice

```
topic::osi::practice::layer-jargon        # what "L2", "L3", "L4", "L7" mean in product talk: switching on MACs, routing on IPs, deciding on ports and connections, deciding on content (URL, headers); layers 5 and 6 are rarely named
topic::osi::practice::addresses-by-layer  # one address per layer: MAC (L2, one link), IP (L3, end to end), port (L4, the process), names and URLs (L7, resolved by DNS); why a host needs both a MAC and an IP
topic::osi::practice::domains             # collision vs broadcast domains: a hub shares one collision domain, each switch port is its own; a switch passes broadcasts, a router or a VLAN boundary stops them
topic::osi::practice::multilayer-devices  # devices that read more than one layer: L3 switch (switches and routes), stateful firewall (L3–L4), L4 load balancer (IPs and ports), L7 proxy, WAF, and next-generation firewall (application content); a device handles its layer and those below
topic::osi::practice::ambiguous-protocols # protocols that fit no single layer: ARP (L2–L3), ICMP (L3 but carried in IP), TLS (between 4 and 7, often called 6), BGP (routing, but an application over TCP 179), MPLS ("layer 2.5"), QUIC (transport over UDP)
topic::osi::practice::troubleshooting     # troubleshooting by layer: bottom-up (link light, cable → MAC, VLAN, ARP → IP, route, gateway → port, firewall → DNS, application), top-down, or divide and conquer from a ping at layer 3; the lowest failing layer is where to look
topic::osi::practice::tools-by-layer      # which check tests which layer: link LEDs and ethtool (L1), ip neigh and the switch's MAC table (L2), ping, traceroute, ip route (L3), ss, nc -z (L4), dig, curl, openssl s_client (L7); tcpdump and Wireshark decode every layer
```

---

## Bloom's Guidance

### Bloom's — the most common gap for the OSI Model

OSI decks are almost all `bloom::remember`: name the seven layers, the PDU at layer 4, the layer of a switch or of
HTTP. Those facts are the vocabulary, but the model is a tool for reasoning about a network: which headers change when
a packet crosses a router (`bloom::apply`), at which layer a symptom such as "ping works but the website doesn't load"
fails (`bloom::analyze`), and where a protocol that fits no single layer belongs, or TCP vs UDP for a workload
(`bloom::evaluate`). Without those cards the layers stay a list to recite and don't help when something breaks.

| Level               | Example card type                                                                                        |
|---------------------|----------------------------------------------------------------------------------------------------------|
| `bloom::remember`   | Which PDU name belongs to layer 2, and which to layer 3?                                                 |
| `bloom::understand` | Why does the destination MAC change at every router while the destination IP stays the same?             |
| `bloom::apply`      | Host 10.0.1.5/24 sends to 10.0.2.9 — whose MAC goes into the frame, and how does the host learn it?      |
| `bloom::analyze`    | `ping 8.8.8.8` works but `ping example.com` fails — which layer is at fault, and what do you check next? |
| `bloom::evaluate`   | Should a live video call run over TCP or UDP? Justify by what each layer 4 guarantee costs               |
