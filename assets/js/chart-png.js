// Use one high-resolution export path for the homepage, studies and observatory.
(() => {
  'use strict';
  const bigEndian = number => Uint8Array.of(number >>> 24, number >>> 16, number >>> 8, number);
  function chunk(type, bytes) {
    const name = new TextEncoder().encode(type);
    const crcTable = new Uint32Array(256);
    for (let n = 0; n < 256; n++) {
      let x = n;
      for (let k = 0; k < 8; k++) x = (x >>> 1) ^ ((x & 1) ? 0xedb88320 : 0);
      crcTable[n] = x;
    }
    let crc = 0xffffffff;
    for (const data of [name, bytes]) {
      for (let i = 0; i < data.length; i++) crc = (crc >>> 8) ^ crcTable[(crc ^ data[i]) & 255];
    }
    return [bigEndian(bytes.length), name, bytes, bigEndian(~crc)];
  }

  // Some embedded WebKit views can draw a chart but return null from canvas.toBlob().
  // Encode the pixels as a lossless RGBA PNG with uncompressed DEFLATE blocks.
  function portablePng(context, width, height) {
    const header = Uint8Array.of(...bigEndian(width), ...bigEndian(height), 8, 6, 0, 0, 0);
    const stride = 4 * width + 1;
    const rows = new Uint8Array(stride * height);
    const pixels = context.getImageData(0, 0, width, height).data;
    for (let y = 0; y < height; y++) {
      // The leading zero in each scanline selects the PNG "None" filter.
      rows.set(pixels.subarray(y * width * 4, (y + 1) * width * 4), y * stride + 1);
    }
    const zlib = new Uint8Array(rows.length + 6 + 5 * Math.ceil(rows.length / 65535));
    zlib.set([0x78, 0x01]);
    let offset = 2, a = 1, b = 0;
    for (let i = 0; i < rows.length; i += 65535) {
      const length = Math.min(rows.length - i, 65535);
      zlib.set([Number(i + length === rows.length), length, length >>> 8, ~length, ~length >>> 8], offset);
      zlib.set(rows.subarray(i, i + length), offset + 5);
      offset += 5 + length;
      for (let j = i; j < i + length; j++) {
        a = (a + rows[j]) % 65521;
        b = (b + a) % 65521;
      }
    }
    zlib.set(bigEndian((b << 16) | a), offset);
    return new Blob([
      Uint8Array.of(137, 80, 78, 71, 13, 10, 26, 10),
      ...chunk('IHDR', header), ...chunk('IDAT', zlib), ...chunk('IEND', new Uint8Array())
    ], { type: 'image/png' });
  }

  window.iastChartPng = async svgBlob => {
    const url = URL.createObjectURL(svgBlob);
    try {
      const image = new Image();
      image.src = url;
      await image.decode();
      const canvas = document.createElement('canvas');
      canvas.width = image.naturalWidth * 2;
      canvas.height = image.naturalHeight * 2;
      const context = canvas.getContext('2d');
      context.drawImage(image, 0, 0, canvas.width, canvas.height);
      const png = canvas.toBlob && await new Promise(resolve => canvas.toBlob(resolve, 'image/png'));
      return png || portablePng(context, canvas.width, canvas.height);
    } finally {
      URL.revokeObjectURL(url);
    }
  };
})();
