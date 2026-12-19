
pipeline {
    agent any

    stages {
        stage('Build') {
            steps{
                sh 'python3 -m venv venv'
                sh './venv/bin/python -m pip install -r requirements.txt'
            }
        }
        stage('Rust') {
            steps {
                sh 'cargo test --locked'
            }
        }
        stage('Test') {
            steps {
                sh 'rm -rf test-reports/'
                sh './venv/bin/python -m xmlrunner -o test-reports/'
            }
            post {
                always {
                    junit '**/test-reports/*.xml' 
                }
            }
        }
    }
}

