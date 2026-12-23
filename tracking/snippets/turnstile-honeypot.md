# Spam control: Turnstile, honeypot and timing

Cloudflare Turnstile free plan: 20 widgets, 10 hostnames each (Cloudflare docs, seen 2026-12-22). Verify the token on the server every time; a token lasts 300 seconds and works once. Fire `generate_lead` only after the server accepts the submission.

## Form (HTML)
```html
<script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>
<div class="cf-turnstile" data-sitekey="YOUR_SITE_KEY"></div>
<p style="position:absolute;left:-9999px" aria-hidden="true">
  <label>Leave this empty <input type="text" name="website2" tabindex="-1" autocomplete="off"></label></p>
<input type="hidden" name="t" value="<?php echo time(); ?>">
```

## Server (plain PHP)
```php
<?php
$secret = getenv('TURNSTILE_SECRET');            // never in the page or the repo
if (!empty($_POST['website2']) || time() - (int)($_POST['t'] ?? 0) < 3) { http_response_code(200); exit('Thanks'); } // silent drop: log the time and reason, no personal details, and check it monthly for real enquiries
$ch = curl_init('https://challenges.cloudflare.com/turnstile/v0/siteverify');
curl_setopt_array($ch, [CURLOPT_POST => true, CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 10,
  CURLOPT_POSTFIELDS => http_build_query(['secret' => $secret, 'response' => $_POST['cf-turnstile-response'] ?? '', 'remoteip' => $_SERVER['REMOTE_ADDR']])]);
$r = json_decode(curl_exec($ch), true);
if (empty($r['success'])) { http_response_code(400); exit('Please try again'); }
// accepted: send the enquiry, then redirect to the thank-you page that fires generate_lead
```

## WordPress
Prefer the form plugin's own Turnstile support. For a custom form, register a REST route with `permission_callback` set to `__return_true`, verify the token with `wp_remote_post` to the same URL, and return an error unless `success` is true. Use a test key on staging and never commit the secret.
