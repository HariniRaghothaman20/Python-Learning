pipeline {
    agent {
        label 'windows'
    }

    options {
        timestamps()
    }

    parameters {
        choice(
            name: 'TEST_SUITE',
            choices: ['all', 'api', 'smoke', 'authorization'],
            description: 'Select which Petstore API tests to run'
        )
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Install dependencies') {
            steps {
                dir('Automation/petstore-automation') {
                    bat 'python -m venv .venv'
                    bat '.venv\\Scripts\\python.exe -m pip install --upgrade pip'
                    bat '.venv\\Scripts\\python.exe -m pip install -r requirements.txt'
                    bat 'if not exist results mkdir results'
                }
            }
        }

        stage('Run tests') {
            steps {
                dir('Automation/petstore-automation') {
                    script {
                        def markerArguments = [
                            all: '',
                            api: '-m api',
                            smoke: '-m smoke',
                            authorization: '-m authorization'
                        ]
                        def selection = markerArguments[params.TEST_SUITE]
                        if (selection == null) {
                            error("Unsupported test selection: ${params.TEST_SUITE}")
                        }

                        bat ".venv\\Scripts\\python.exe -m pytest ${selection} --junitxml=results\\junit.xml"
                    }
                }
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true,
                testResults: 'Automation/petstore-automation/results/junit.xml'
            archiveArtifacts allowEmptyArchive: true,
                artifacts: 'Automation/petstore-automation/report.html, Automation/petstore-automation/pytest.log, Automation/petstore-automation/results/junit.xml'
        }
    }
}
