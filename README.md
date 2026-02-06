# QR Code Generator from Scratch

This is a QR code generator built completely from scratch in Python. It does not use any external QR libraries.
It takes a string input and generates a QR code image (PNG) and a console visualization.

## Capabilities
- Version: 1 (21x21 size)
- Error Correction: Medium (Recovers ~15% damage)
- Encoding: Byte Mode (ASCII)
- Capacity: Max 14 characters

## Project Structure
- main.py: Handles text-to-binary encoding and orchestrates the     flow.
- galois.py: Implements Galois Field (GF256) math and Reed-Solomon error correction.
- matrix.py: Handles the grid, pattern placement, masking, and PNG generation.

## Usage
1. Open terminal
2. Run: uv run main.py
3. Output saved to: final_qr.png
