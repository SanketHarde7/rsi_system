// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract RSIVerifier {
    struct CycleData {
        string problemHash;
        string solutionHash;
        uint256 passRate; 
        uint256 timestamp;
    }

    mapping(uint256 => CycleData[]) public cycleRecords;

    event RecordSaved(uint256 indexed version, string problemHash, uint256 passRate);

    function saveRecord(
        uint256 _version, 
        string memory _problemHash, 
        string memory _solutionHash, 
        uint256 _passRate
    ) public {
        cycleRecords[_version].push(CycleData({
            problemHash: _problemHash,
            solutionHash: _solutionHash,
            passRate: _passRate,
            timestamp: block.timestamp
        }));

        emit RecordSaved(_version, _problemHash, _passRate);
    }

    function getRecordCount(uint256 _version) public view returns (uint256) {
        return cycleRecords[_version].length;
    }
}