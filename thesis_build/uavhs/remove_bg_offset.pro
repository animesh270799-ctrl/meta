; Set the background of the offset-added image back to 0, band by band.
; Background = pixels that are exactly 0.17925 (they were 0 before the offset was added
; with Band Math "float(b1) + 0.17925" on the ROI-masked image subset_200526).
; Run in ENVI + IDL:  .compile 'remove_bg_offset.pro'   then   remove_bg_offset
pro remove_bg_offset
  compile_opt idl2
  e = ENVI(/CURRENT)                       ; if ENVI is not open, use: e = ENVI(/HEADLESS)
  if e eq !NULL then e = ENVI(/HEADLESS)

  inFile  = 'D:\Coalighned\24_02_2026\POSITIVE REF\240226_corrected_added'      ; the DATA file (no .hdr); add .dat if your file has it
  outFile = 'D:\Coalighned\24_02_2026\POSITIVE REF\240226_corrected_added_bg0'
  offset  = 0.17925                        ; single-precision, same as Band Math used

  raster = e.OpenRaster(inFile)
  nb = raster.NBANDS

  ; background mask from two bands (band 1 and band 101): both equal to the offset
  b1   = raster.GetData(BANDS=0)
  b101 = raster.GetData(BANDS=100)
  bg = where((b1 eq offset) and (b101 eq offset), nbg)
  print, 'Background pixels found: ', nbg, '  of ', n_elements(b1)
  b1 = 0 & b101 = 0

  ; output raster keeps wavelengths, map info and band names of the input
  outRaster = ENVIRaster(URI=outFile, INHERITS_FROM=raster, DATA_TYPE='float')
  for b = 0, nb - 1 do begin
    data = raster.GetData(BANDS=b)
    if nbg gt 0 then data[bg] = 0.0
    outRaster.SetData, data, BANDS=b
    if (b mod 50) eq 0 then print, 'band ', b + 1, ' of ', nb
  endfor
  outRaster.Save
  print, 'Saved: ', outFile
end
