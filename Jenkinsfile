pipeline {
    agent any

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
                    bat '''
                        @echo off
                        if defined JENKINS_PYTHON (
                            "%JENKINS_PYTHON%" --version
                            if errorlevel 1 exit /b 1
                            "%JENKINS_PYTHON%" -m venv .venv
                        ) else (
                            where py >nul 2>nul
                            if not errorlevel 1 (
                                py -3 --version
                                if errorlevel 1 (
                                    echo The py launcher is installed but Python 3 could not be located.
                                    exit /b 1
                                )
                                py -3 -m venv .venv
                            ) else (
                                where python >nul 2>nul
                                if errorlevel 1 (
                                    echo Python was not found. Add Python to the Jenkins service PATH or set JENKINS_PYTHON to the full path of python.exe.
                                    exit /b 1
                                )
                                python --version
                                if errorlevel 1 exit /b 1
                                python -m venv .venv
                            )
                        )
                        if errorlevel 1 exit /b 1
                    '''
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
