# Contributing to Wealth Management Data Platform

Thank you for your interest in contributing to this project! This guide will help you get started.

## 🎯 Project Purpose

This project generates synthetic wealth management data for Elasticsearch demonstrations and testing. All data is fake and intended for educational purposes only.

## 🚀 Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR-USERNAME/Finance_Demo.git
   cd Finance_Demo
   ```
3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
4. **Set up configuration**:
   ```bash
   cp config_example.py config.py
   # Edit config.py with your Elasticsearch credentials
   ```

## 🤝 How to Contribute

### Reporting Issues

- Use the GitHub issue tracker
- Provide clear description and reproduction steps
- Include Python version and OS information
- Attach relevant error messages or logs

### Suggesting Enhancements

- Open an issue with the "enhancement" label
- Describe the feature and its use case
- Explain how it benefits the project

### Code Contributions

1. **Create a branch** for your feature or fix:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Make your changes**:
   - Follow existing code style
   - Add comments for complex logic
   - Update documentation if needed

3. **Test your changes**:
   - Generate data and verify it works
   - Test uploads to Elasticsearch
   - Check for any errors

4. **Commit your changes**:
   ```bash
   git add .
   git commit -m "Add feature: description of your changes"
   ```

5. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```

6. **Open a Pull Request**:
   - Provide clear description of changes
   - Reference any related issues
   - Explain testing performed

## 📝 Code Guidelines

### Python Style

- Follow PEP 8 style guidelines
- Use meaningful variable and function names
- Add docstrings to functions and classes
- Keep functions focused and modular

### Data Generation

- Ensure generated data remains realistic
- Maintain consistency across datasets
- Document any new fields or data types
- Consider performance for large datasets

### Documentation

- Update README.md for major features
- Add code comments for complex logic
- Update schema documentation when adding fields
- Include usage examples

## 🔒 Security

- **NEVER commit credentials** (API keys, passwords)
- Use `config.py` for sensitive information
- Keep `config.py` in `.gitignore`
- Use environment variables when appropriate

## 📊 Data Privacy

- All data generated must be **synthetic only**
- Do not use real names, addresses, or financial information
- Maintain the educational purpose of the project

## 🧪 Testing

Before submitting a PR:

1. Generate all datasets:
   ```bash
   python3 generate_account_info.py
   python3 generate_trade_data.py
   python3 generate_10k_emails.py
   ```

2. Verify CSV files are created correctly

3. Test uploads (if you have Elasticsearch access):
   ```bash
   python3 upload_accounts.py
   python3 upload_trades.py
   python3 upload_to_elasticsearch.py
   ```

## 💡 Ideas for Contributions

### Easy
- Fix typos in documentation
- Improve error messages
- Add more realistic data variations
- Enhance logging output

### Medium
- Add new data fields to existing datasets
- Create additional visualization examples
- Improve data generation performance
- Add data validation functions

### Advanced
- Add new dataset types
- Implement data relationship validation
- Create Kibana dashboard templates
- Add machine learning examples

## 📞 Questions?

- Open an issue for questions
- Check existing issues and documentation first
- Be respectful and constructive

## 📜 License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for making this project better! 🙏

