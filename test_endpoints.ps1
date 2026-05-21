$endpoints = @(
    "http://127.0.0.1:8000/payments/",
    "http://127.0.0.1:8000/payments/create/",
    "http://127.0.0.1:8000/payments/discounts/",
    "http://127.0.0.1:8000/payments/discounts/create/",
    "http://127.0.0.1:8000/payments/dashboard/",
    "http://127.0.0.1:8000/payments/quick-payment/"
);

foreach ($endpoint in $endpoints) {
    Write-Host "Testing: $endpoint" -ForegroundColor Cyan;
    try {
        $response = Invoke-WebRequest -Uri $endpoint -UseBasicParsing -Method GET -ErrorAction Stop;
        Write-Host "Status Code: $($response.StatusCode) - SUCCESS" -ForegroundColor Green;
    } catch {
        $statusCode = $_.Exception.Response.StatusCode.value__;
        if ($statusCode) {
            Write-Host "Status Code: $statusCode - ERROR" -ForegroundColor Red;
            Write-Host "Error Message: $($_.Exception.Message)" -ForegroundColor Yellow;
        } else {
            Write-Host "Connection Failed - ERROR" -ForegroundColor Red;
            Write-Host "Error Message: $($_.Exception.Message)" -ForegroundColor Yellow;
        }
    }
    Write-Host "";
}
