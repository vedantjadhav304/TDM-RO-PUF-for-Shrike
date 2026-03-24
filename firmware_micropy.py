from machine import UART, Pin
import time

# Hardware Reset (Kept exactly as it was in your working script)
reset_pin = Pin(2, Pin.OUT, value=1)
reset_pin.value(1)
time.sleep(1)
reset_pin.value(0)
time.sleep(1)

# Initialize UART0 (TX=GPIO0, RX=GPIO1)
uart = UART(0, baudrate=115200, tx=Pin(0), rx=Pin(1))

print("FPGA Booted. Requesting 50 PUF Keys for Stability Test...\n")

key_history = []
failed_reads = 0

for i in range(50):
    # Clear any old junk from the buffer
    while uart.any():
        uart.read()
        
    # Send a single byte to trigger the FPGA state machine
    uart.write(b'\xFF')
    
    # Wait using the exact same timing from your adder script
    time.sleep(0.5)
    
    if uart.any():
        reply = uart.read(1)[0]
        print(f"Read {i+1:02d}/50: Key = {reply:08b} (0x{reply:02X})")
        key_history.append(reply)
    else:
        print(f"Read {i+1:02d}/50: No response.")
        failed_reads += 1
        
    time.sleep(0.1) # Brief pause before next request

# Calculate and print final stability
if key_history:
    baseline_key = max(set(key_history), key_history.count)
    stability = (key_history.count(baseline_key) / len(key_history)) * 100
    
    print("\n--- TEST COMPLETE ---")
    print(f"Baseline Key:      {baseline_key:08b} (0x{baseline_key:02X})")
    print(f"Failed Reads:      {failed_reads}")
    print(f"Silicon Stability: {stability:.2f}%")