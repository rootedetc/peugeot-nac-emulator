// This function runs in the NAC browser.
function addNumbers(a, b) {
    return a + b;
}

// The command app sends this return value back to the PC.
return {
    message: 'Hello from NAC',
    sum: addNumbers(19, 23),
    platform: navigator.platform
};
