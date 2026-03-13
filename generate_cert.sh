#!/bin/bash

DOMAIN="d1hvi6xs55woen.cloudfront.net"
CONFIG_FILE="openssl.conf"

# Create OpenSSL config for SAN
cat <<EOF > $CONFIG_FILE
[req]
distinguished_name = req_distinguished_name
x509_extensions = v3_req
prompt = no

[req_distinguished_name]
CN = $DOMAIN

[v3_req]
keyUsage = keyEncipherment, dataEncipherment
extendedKeyUsage = serverAuth
subjectAltName = @alt_names

[alt_names]
DNS.1 = $DOMAIN
EOF

echo "Generating private key..."
openssl genrsa -out server.key 2048

echo "Generating self-signed certificate with SAN for $DOMAIN..."
openssl req -new -x509 -sha256 -key server.key -out server.crt -days 3650 -config $CONFIG_FILE -extensions v3_req

echo "------------------------------------------------"
echo "Certificate generated: server.crt and server.key"
echo "------------------------------------------------"
echo "To make your browser trust this certificate on macOS:"
echo "1. Run: sudo security add-trusted-cert -d -r trustRoot -k /Library/Keychains/System.keychain server.crt"
echo "Or manually:"
echo "1. Double-click server.crt"
echo "2. Find 'd1hvi6xs55woen.cloudfront.net' in Keychain Access"
echo "3. Double-click it, expand 'Trust', and set 'When using this certificate' to 'Always Trust'"

rm $CONFIG_FILE
