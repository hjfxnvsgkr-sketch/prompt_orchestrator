# Azure Infrastructure – Prompt Orchestrator (dev / test)

This document describes the Azure development / test environment used by Prompt Orchestrator. It does **not** contain any secrets.

## 1. Overview

- Subscription: "Azure subscription 1" (dev / test).
- Resource group: `rg-metacortex-dev`.
- Main compute: Windows VM `win-dev-01` in region West US 2.
- Networking: virtual network, network interface, network security group and public IP associated with `win-dev-01`.

## 2. Resources

| Type             | Name               | Notes                                         |
| ---------------- | ------------------ | --------------------------------------------- |
| Resource group   | `rg-metacortex-dev`| Holds all dev / test resources                |
| VM               | `win-dev-01`       | Backend host and/or Windows build environment |
| Virtual network  | `vnet-westus2`     | Network for `win-dev-01`                      |
| Network interface| `win-dev-01135_z1` | Interface attached to the VM                  |
| Network SG       | `win-dev-01-nsg`   | Network security group for the VM             |
| Public IP        | `win-dev-01-ip`    | Public IP address assigned to the VM          |

## 3. Relationship to the desktop app

- The desktop app and CLI do **not** connect to Azure resources directly.
- All traffic from the app goes to the backend over HTTPS (using `PO_BACKEND_URL`), and the backend then talks to Azure.
- Azure subscription IDs, secrets, and credentials live only on the server side and are never stored in the desktop app or this repository.

## 4. Access & security notes

- Access to the Azure subscription and resource group should be limited to a small number of developers/ops engineers with least-privilege roles.
- Remote access to `win-dev-01` should use strong authentication and IP restrictions (for example via Bastion or locked-down RDP).
- Backups and restore procedures for the VM and any attached disks should be documented separately. [TODO: link deployment/backup docs when available]
