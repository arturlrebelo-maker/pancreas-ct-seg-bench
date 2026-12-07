#!/bin/bash
# Self-hosted GitHub Actions runner on a small Azure VM (generic helper; no data, no models).
# Usage in Azure Cloud Shell (Bash):  curl -sL <raw url of this file> | bash -s <RUNNER_TOKEN>
# The token comes from: GitHub repo > Settings > Actions > Runners > New self-hosted runner (valid 1 h).
set -e
T="${1:?missing runner token}"
RG=rg-pancvasc; L=northeurope; VM=pv-runner; SIZE=Standard_B2s
REPO_URL=https://github.com/arturlrebelo-maker/pancvasc
az group show -n $RG -o none 2>/dev/null || az group create -n $RG -l westeurope -o none
if az vm show -g $RG -n $VM -o none 2>/dev/null; then echo "runner VM already exists – nothing to do"; exit 0; fi
cat > /tmp/runner-init.sh <<INIT
#!/bin/bash
set -x
export DEBIAN_FRONTEND=noninteractive
for i in 1 2 3 4 5; do apt-get -qq update && apt-get -qq install -y python3-pip python3-venv unzip jq git curl ca-certificates gnupg && break; sleep 20; done
curl -sL https://aka.ms/InstallAzureCLIDeb | bash
curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg -o /usr/share/keyrings/githubcli-archive-keyring.gpg
echo "deb [arch=amd64 signed-by=/usr/share/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" > /etc/apt/sources.list.d/github-cli.list
apt-get -qq update && apt-get -qq install -y gh
fallocate -l 4G /swapfile && chmod 600 /swapfile && mkswap /swapfile && swapon /swapfile
id runner >/dev/null 2>&1 || useradd -m -s /bin/bash runner
echo "runner ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/runner
mkdir -p /home/runner/a && cd /home/runner/a
V=\$(curl -s https://api.github.com/repos/actions/runner/releases/latest | jq -r .tag_name | tr -d v)
curl -sL -o r.tgz https://github.com/actions/runner/releases/download/v\$V/actions-runner-linux-x64-\$V.tar.gz
tar xzf r.tgz && chown -R runner:runner /home/runner
./bin/installdependencies.sh
sudo -u runner ./config.sh --unattended --url $REPO_URL --token $T --labels pancvasc --name azure-runner --replace
echo "/home/runner/.local/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin" > .path && chown runner:runner .path
./svc.sh install runner && ./svc.sh start
INIT
az vm create -g $RG -n $VM -l $L --size $SIZE --image Ubuntu2204 --custom-data /tmp/runner-init.sh \
  --public-ip-sku Standard --nsg-rule NONE --vnet-name pv-vnet-$L --subnet pv-sub \
  --os-disk-size-gb 64 --storage-sku StandardSSD_LRS --os-disk-delete-option Delete --nic-delete-option Delete \
  --admin-username pv --generate-ssh-keys --tags pancvasc=runner -o table
rm -f /tmp/runner-init.sh
echo "OK – the runner appears in GitHub > Settings > Actions > Runners in ~5–10 min."
