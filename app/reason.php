<?php
    // Set headers for JSON response
    header("Access-Control-Allow-Origin: *");
    header("Content-Type: application/json; charset=UTF-8");
    
    // Your dropdown list data
    $data = [
        "ALREADY OCCUPIED",
        "OUT OF REACH",
        "DEVICE/ACCESSORIES UNAVAILABLE",
        "CUSTOMER NOT AVAILABLE",
        "NON-COOPERATIVE CUSTOMER",
        "NO CONTACT/NOT RESPONDING",
        "SHOWROOM CLOSED",
        "LOCAL TRANSPORT N/A",
        "VEHICLE IN TRANSIT",
        "ALREADY INSTALLED"
    ];

    // Send JSON response
    echo json_encode([
        "success" => true,
        "message" => "Dropdown list fetched successfully",
        "data" => $data
    ]);


?>