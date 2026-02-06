import galois
import matrix

def encode_text(text, version=1, error_correction='M', mode='byte'):
    ## Capacity of QR Code
    if version == 1 and error_correction == 'M' and mode == 'byte':
        capacity = 128

    encoded_text = ""

    ## Byte mode
    if mode == "byte":
        encoded_text += "0100"
    
    ## Character count indicator
    char_count_indicator = format(len(text), '08b')
    encoded_text += char_count_indicator
    
    ## Text data
    for char in text:
        encoded_text += format(ord(char), '08b')
    
    ## Terminator
    if len(encoded_text) + 4 > capacity:
        encoded_text += "0" * (capacity - len(encoded_text))
    else:
        encoded_text += "0" * 4
    
    ## Bit Padding
    if len(encoded_text) % 8 != 0:
        encoded_text += "0" * (8 - len(encoded_text) % 8)
    
    ## Alternating pattern of 236 and 17
    patter_236 = "11101100"
    patter_17 = "00010001"
    extra_capacity = capacity - len(encoded_text)
    
    for i in range(int(extra_capacity/8)):
        if i % 2 == 0:
            encoded_text += patter_236
        else:
            encoded_text += patter_17

    rs_encoded_data = galois.rs_encode_msg(bits_to_bytes(encoded_text), 10)
    encoded_text += bytes_to_bits(rs_encoded_data)
        
    return encoded_text

def bits_to_bytes(bits):
    bytes = []
    for i in range(0, len(bits), 8):
        bytes.append(int(bits[i:i+8], 2))
    return bytes

def bytes_to_bits(bytes):
    bits = ""
    for byte in bytes:
        bits += format(byte, '08b')
    return bits

if __name__ == "__main__":
    matrix.generate_qr("Hello!", encode_text("Hllo000000000!"))