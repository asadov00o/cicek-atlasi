$ErrorActionPreference='Stop'
$key=[System.Security.Cryptography.RSA]::Create(2048)
$sha=[System.Security.Cryptography.HashAlgorithmName]::SHA256
$padding=[System.Security.Cryptography.RSASignaturePadding]::Pkcs1
$req=[System.Security.Cryptography.X509Certificates.CertificateRequest]::new("CN=Cicek Atlasi Demo",$key,$sha,$padding)
$cert=$req.CreateSelfSigned([DateTimeOffset]::new(2024,1,1,0,0,0,[TimeSpan]::Zero),[DateTimeOffset]::new(2050,1,1,0,0,0,[TimeSpan]::Zero))
[Console]::WriteLine([Convert]::ToBase64String($cert.RawData))
[Console]::WriteLine([Convert]::ToBase64String($key.ExportSubjectPublicKeyInfo()))
$msg=[Convert]::FromBase64String([Console]::ReadLine())
$sig=$key.SignData($msg,$sha,$padding)
if (!$key.VerifyData($msg,$sig,$sha,$padding)) {throw 'Signature failed'}
[Console]::WriteLine([Convert]::ToBase64String($sig))
$key.Dispose()
