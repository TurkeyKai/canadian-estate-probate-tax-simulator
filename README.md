# Canadian Ontario Estate Probate & CRA Deemed-Disposition Simulator

[![CI](https://github.com/TurkeyKai/canadian-estate-probate-tax-simulator/actions/workflows/ci.yml/badge.svg)](https://github.com/TurkeyKai/canadian-estate-probate-tax-simulator/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-15803d.svg)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)

> **Ontario 1.5% Probate Fees, CRA Terminal Deemed Disposition, Beneficiary Designations & Spousal Rollover (EN + 中文详解)**  
> Zero-dependency Canadian estate & family wealth simulator modeling **Ontario Estate Administration Tax (Probate)**, CRA **deemed disposition at death** (100% RRSP/RRIF income inclusion + 50% non-registered capital gains + tax-free Primary Residence & TFSA), comparing Unplanned vs. Named Beneficiaries vs. Spousal Rollover.  
> 加拿大安省遗产认证费（Probate 1.5%）与 CRA 视同出售身后税模拟器：量化 RRSP/RRIF 100% 计税冲击、指定受益人省税额及配偶免税延递红利。

```bash
PYTHONPATH=src python3 -m ca_estate_sim --rrsp 650000 --report docs/sample_report.html
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
