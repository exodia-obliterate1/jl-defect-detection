# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an image dataset for manufacturing defect detection (binary classification). It contains labeled product images used for training/evaluating ML models that perform visual quality inspection.

## Dataset Structure

- `correct/` — Images of products that pass quality inspection (no defects)
- `incorrect/` — Images of products that fail quality inspection (defective)

Images are photos of labeled products/containers with alphanumeric markings and barcodes. The defect detection task involves distinguishing properly marked products from those with malformed or incorrect markings.

## Notes

- This is a data-only project — no build system, dependencies, or runnable code
- The dataset is minimal (one image per class) and would need expansion for practical model training
- Images follow WhatsApp naming convention (IMG-YYYYMMDD-WA####.jpg)
