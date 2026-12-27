"""The cartridge's length and sum, in its header."""
b = bytearray(open('build/scene.bin', 'rb').read()); b += bytes(-len(b) % 131072); b[0x1a4:0x1a8] = (len(b)-1).to_bytes(4, 'big')
b[0x18e:0x190] = (sum(b[i] << 8 | b[i+1] for i in range(0x200, len(b), 2)) & 0xffff).to_bytes(2, 'big'); open('build/scene.bin', 'wb').write(b); print('build/scene.bin', len(b)//1024, 'KB')
