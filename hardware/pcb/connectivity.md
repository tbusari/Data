# Connectivity

| Net | Connections |
|---|---|
| `+1V2` | U7.5 (OUT), U1.9 (VCC_1V2), U1.22 (VCC_1V2), U1.29 (VCC_1V2_PLL), C2.1 (1), C4.1 (1) |
| `+2V5_VPP` | U8.5 (OUT), U1.7 (VPP_2V5), C5.1 (1) |
| `+3V3` | U6.5 (OUT), U1.5 (VCCIO_3V3), U1.30 (VCCIO_3V3), U1.33 (VCCIO_3V3), U2.16 (VCC), U3.16 (VCC), U4.5 (VCC), U9.8 (VCC), Y1.4 (VDD), Y1.1 (EN), U10.15 (VCC), U10.3 (VCCIO), J5.1 (VCC), R3.1 (1), R4.1 (1), R5.1 (1), C1.1 (1), C3.1 (1), C6.1 (1), C7.1 (1), C8.1 (1), C9.1 (1), C10.1 (1) |
| `+5V` | U5.3 (VOUT), U6.1 (IN), U7.1 (IN), U8.1 (IN), U6.3 (EN), U7.3 (EN), U8.3 (EN), C12.1 (1) |
| `CLK_48M` | Y1.3 (OUT), U1.6 (IO_CLK_48M) |
| `CRESET_B` | U1.15 (CRESET_B), R4.2 (2) |
| `FLASH_WP_N` | U9.3 (WP_N), U9.7 (HOLD_N) |
| `GND` | U1.1 (GND_PAD), U1.49 (EP_GND), U2.8 (GND), U3.8 (GND), U4.2 (GND), U5.2 (GND), U6.2 (GND), U7.2 (GND), U8.2 (GND), U9.4 (GND), Y1.2 (GND), U10.8 (GND), U10.13 (GND2), J1.5 (GND), J2.5 (GND), J3.2 (GND), J4.5 (GND), J4.6 (SHIELD), J5.6 (GND), D1.2 (A), SW1.2 (B), C1.2 (2), C2.2 (2), C3.2 (2), C4.2 (2), C5.2 (2), C6.2 (2), C7.2 (2), C8.2 (2), C9.2 (2), C10.2 (2), C11.2 (2), C12.2 (2), LED1.1 (K), LED2.1 (K), LED3.1 (K) |
| `IO_LED1` | R10.2 (2), U1.2 (IO_LED_LOCK) |
| `IO_LED2` | R11.2 (2), U1.3 (IO_LED_STARTED) |
| `IO_LED3` | R12.2 (2), U1.4 (IO_LED_KEY) |
| `KEYFILL_RX` | U10.1 (TXD), U1.46 (IO_KEYFILL_RX) |
| `KEYFILL_TX` | U10.4 (RXD), U1.47 (IO_KEYFILL_TX) |
| `LED_LED1` | LED1.2 (A), R10.1 (1) |
| `LED_LED2` | LED2.2 (A), R11.1 (1) |
| `LED_LED3` | LED3.2 (A), R12.1 (1) |
| `MODE_RS422_N` | U1.10 (IO_MODE_RS422_N), R5.2 (2) |
| `PCM_CLK_IN` | U2.3 (1Y), U1.35 (IO_PCM_CLK_IN) |
| `PCM_DATA_IN` | U2.5 (2Y), U1.36 (IO_PCM_DATA_IN) |
| `RX_CLK_N` | J1.2 (CLK_N), U2.1 (1B), R1.2 (2) |
| `RX_CLK_P` | J1.1 (CLK_P), U2.2 (1A), R1.1 (1) |
| `RX_DATA_N` | J1.4 (DATA_N), U2.7 (2B), R2.2 (2) |
| `RX_DATA_P` | J1.3 (DATA_P), U2.6 (2A), R2.1 (1) |
| `RX_EN` | U2.4 (G), U3.4 (G), U2.12 (G_N), U3.12 (G_N) |
| `SPI_SCK` | U1.14 (SPI_SCK), U9.6 (CLK), J5.2 (SCK) |
| `SPI_SI` | U1.13 (SPI_SI), U9.2 (DO), J5.4 (SO) |
| `SPI_SO` | U1.11 (SPI_SO), U9.5 (DI), J5.3 (SI) |
| `SPI_SS` | U1.17 (SPI_SS), U9.1 (CS_N), J5.5 (SS) |
| `TTL_CLK_BUF` | U4.6 (1Y), U1.42 (IO_TTL_CLK_IN) |
| `TTL_CLK_IN` | J1.6 (TTL_CLK), U4.1 (1A) |
| `TTL_DATA_BUF` | U4.4 (2Y), U1.43 (IO_TTL_DATA_IN) |
| `TTL_DATA_IN` | J1.7 (TTL_DATA), U4.3 (2A) |
| `TX_CLK` | U1.37 (IO_TX_CLK), U3.1 (1A), J2.6 (TTL_CLK) |
| `TX_CLK_N` | U3.3 (1Z), J2.2 (CLK_N) |
| `TX_CLK_P` | U3.2 (1Y), J2.1 (CLK_P) |
| `TX_DATA` | U1.38 (IO_TX_DATA), U3.7 (2A), J2.7 (TTL_DATA) |
| `TX_DATA_N` | U3.5 (2Z), J2.4 (DATA_N) |
| `TX_DATA_P` | U3.6 (2Y), J2.3 (DATA_P) |
| `USB_DM` | J4.2 (D-), U10.6 (USBDM) |
| `USB_DP` | J4.3 (D+), U10.7 (USBDP) |
| `USB_VBUS` | J4.1 (VBUS), U10.16 (RESET_N) |
| `VIN_28V` | J3.1 (VIN), D2.2 (A), D1.1 (K) |
| `VIN_PROT` | D2.1 (K), U5.1 (VIN), U5.4 (EN), C11.1 (1) |
| `ZEROIZE_N` | U1.48 (IO_ZEROIZE_N), R3.2 (2), SW1.1 (A) |
