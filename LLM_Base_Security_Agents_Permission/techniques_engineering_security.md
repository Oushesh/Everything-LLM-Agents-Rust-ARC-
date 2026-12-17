## ECC (Elliptic Cryptography)
   Technologies and how this work in practice.

## Elliptic Curve Cryptography (ECC) Explained: How it wors and why it matters
   ECC gets strong security from small keys because the elliptic curve discrete algorithm problem is hard, and this article coverss the math behind it, a worked example, the main algorithms and curves. 


   How it compares with RSA, Python code and quantum thread behind the move to post-quantum cryptogrpahy.


## Technology behind: 
   [The Technology Behind ECC – How Elliptic Curve Cryptography Works](https://the-real-secrets.medium.com/the-technology-behind-ecc-how-elliptic-curve-cryptography-works-580012567e60)

   ECC is the concept behind the HTTPS connections and crypto wallets you use every day, but most explanations either focus too much on the formulas or just make a quick comparison to RSA. 

##  Key Point: 
    ECC isn't a single encryptiiojn algorithm. It's a mathematical foundation, and a couple of cryptographic schemes are built on top of it: 

    * Key Exchange: 2 parties agree on a shared secret over a public channel, as in ECDH.

    * Digitial Signatures: You sign Data with your private key, and anyone can verify the signature with your public key, as in ECDSA and EdDSA

    * Encryption: ECC is combined with a symmetric cipher to encrypt data, as in ECIES.
 
## How Elliptic Curve Cryptography works
   ECC is based on one operation, which is adding poitns on a curve. 
   Key generation, signtrues and key exchange are all built on top of it, so I'll explain the math step by step

## Equation of Elliptic Curves:
   ```
   equation: y^2 = x^3 + ax + b
   Short weierstrass form of an elliptic curve.
   ```

   ```
   Computers store the numbers with limited precision, so every calculation adds a small error. Cryptography needs exact results. If 2 parties calculate the same key and get answers that differ in the tenth decimal place, the keys won't match. 
   ```

   ```
   y^2 = x^3 + ax + b (mod p)
   Elliptic curve equation over a finite field.
   ```
   
   Operations in 

## Point Addition and point doubling: 
   The key property of an elliptic curve is that you can add 2 points and get a third point on the same curve.       


## 