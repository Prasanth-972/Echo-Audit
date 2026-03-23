// SPDX-License-Identifier: MIT
pragma solidity ^0.8.19;

contract AuditReportRegistry {
    struct ReportRecord {
        bytes32 reportHash;
        uint256 timestamp;
        address auditor;
        string reportId;
        bool isValid;
    }

    // Mapping from report ID to report record
    mapping(string => ReportRecord) public reports;
    
    // Array to store all report IDs for enumeration
    string[] public reportIds;
    
    // Mapping from hash to report ID for quick lookup
    mapping(bytes32 => string) public hashToReportId;
    
    // Events
    event ReportRegistered(
        string indexed reportId,
        bytes32 indexed reportHash,
        uint256 timestamp,
        address auditor
    );
    
    event ReportVerified(
        string indexed reportId,
        bool isValid,
        uint256 verificationTime
    );
    
    // Modifier to ensure report exists
    modifier reportExists(string memory _reportId) {
        require(reports[_reportId].timestamp > 0, "Report does not exist");
        _;
    }
    
    // Register a new audit report hash
    function registerReport(
        string memory _reportId,
        bytes32 _reportHash
    ) public returns (bool) {
        require(_reportHash != bytes32(0), "Invalid hash");
        require(reports[_reportId].timestamp == 0, "Report already registered");
        require(bytes(_reportId).length > 0, "Report ID cannot be empty");
        
        // Create new report record
        reports[_reportId] = ReportRecord({
            reportHash: _reportHash,
            timestamp: block.timestamp,
            auditor: msg.sender,
            reportId: _reportId,
            isValid: true
        });
        
        // Add to report IDs array
        reportIds.push(_reportId);
        
        // Map hash to report ID
        hashToReportId[_reportHash] = _reportId;
        
        // Emit event
        emit ReportRegistered(_reportId, _reportHash, block.timestamp, msg.sender);
        
        return true;
    }
    
    // Verify report integrity by comparing stored hash with calculated hash
    function verifyReport(
        string memory _reportId,
        bytes32 _currentHash
    ) public view returns (bool) {
        require(reports[_reportId].timestamp > 0, "Report does not exist");
        
        return reports[_reportId].reportHash == _currentHash;
    }
    
    // Get report details
    function getReport(string memory _reportId) 
        public 
        view 
        reportExists(_reportId) 
        returns (
            bytes32 reportHash,
            uint256 timestamp,
            address auditor,
            string memory reportId,
            bool isValid
        ) 
    {
        ReportRecord memory report = reports[_reportId];
        return (
            report.reportHash,
            report.timestamp,
            report.auditor,
            report.reportId,
            report.isValid
        );
    }
    
    // Get total number of registered reports
    function getReportCount() public view returns (uint256) {
        return reportIds.length;
    }
    
    // Get all report IDs (for pagination or listing)
    function getReportIds(uint256 _offset, uint256 _limit) 
        public 
        view 
        returns (string[] memory) 
    {
        uint256 end = _offset + _limit;
        if (end > reportIds.length) {
            end = reportIds.length;
        }
        
        string[] memory result = new string[](end - _offset);
        for (uint256 i = _offset; i < end; i++) {
            result[i - _offset] = reportIds[i];
        }
        
        return result;
    }
    
    // Check if a hash exists in the registry
    function hashExists(bytes32 _hash) public view returns (bool) {
        return bytes(hashToReportId[_hash]).length > 0;
    }
    
    // Get report ID by hash
    function getReportIdByHash(bytes32 _hash) public view returns (string memory) {
        return hashToReportId[_hash];
    }
    
    // Invalidate a report (only by original auditor or contract owner)
    function invalidateReport(string memory _reportId) public returns (bool) {
        require(reports[_reportId].timestamp > 0, "Report does not exist");
        require(
            msg.sender == reports[_reportId].auditor || msg.sender == contractOwner,
            "Only auditor or owner can invalidate"
        );
        
        reports[_reportId].isValid = false;
        
        emit ReportVerified(_reportId, false, block.timestamp);
        
        return true;
    }
    
    // Contract owner
    address private contractOwner;
    
    constructor() {
        contractOwner = msg.sender;
    }
    
    modifier onlyOwner() {
        require(msg.sender == contractOwner, "Only owner can call this function");
        _;
    }
    
    function getOwner() public view returns (address) {
        return contractOwner;
    }
    
    function transferOwnership(address newOwner) public onlyOwner {
        require(newOwner != address(0), "New owner cannot be zero address");
        contractOwner = newOwner;
    }
}
